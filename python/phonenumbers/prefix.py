"""Utilities for handling prefix dictionaries"""

from bisect import bisect_right
try:
    from collections.abc import MutableMapping
except ImportError:  # pragma no cover
    from collections import MutableMapping

from .util import U_EMPTY_STRING, U_PLUS
from .phonenumberutil import format_number, PhoneNumberFormat

_LOCALE_NORMALIZATION_MAP = {"zh_TW": "zh_Hant", "zh_HK": "zh_Hant", "zh_MO": "zh_Hant"}


class ChunkedPrefixData(MutableMapping):
    """Prefix dictionary that is split into chunks which are loaded on demand.

    The chunks argument is a list of (first_prefix, loader) pairs, sorted by
    first_prefix.  The loader for a chunk returns a dictionary that holds all of
    the prefixes from first_prefix up to the first_prefix of the next chunk.
    """
    def __init__(self, chunks):
        self._first_prefixes = [first_prefix for first_prefix, _ in chunks]
        self._loaders = [loader for _, loader in chunks]
        self._chunks = [None] * len(chunks)

    def _chunk(self, index):
        chunk = self._chunks[index]
        if chunk is None:
            # Loading is an import, so threads that get here at the same time
            # all end up with the same dictionary.
            chunk = self._chunks[index] = self._loaders[index]()
        return chunk

    def _chunk_for_prefix(self, prefix):
        return self._chunk(max(bisect_right(self._first_prefixes, prefix) - 1, 0))

    def load_all(self):
        """Force all of the chunks to be loaded immediately"""
        for index in range(len(self._chunks)):
            self._chunk(index)

    def __contains__(self, prefix):
        return prefix in self._chunk_for_prefix(prefix)

    def __getitem__(self, prefix):
        return self._chunk_for_prefix(prefix)[prefix]

    def __setitem__(self, prefix, value):
        self._chunk_for_prefix(prefix)[prefix] = value

    def __delitem__(self, prefix):
        del self._chunk_for_prefix(prefix)[prefix]

    def __iter__(self):
        for index in range(len(self._chunks)):
            for prefix in self._chunk(index):
                yield prefix

    def __len__(self):
        return sum(len(self._chunk(index)) for index in range(len(self._chunks)))


def _may_fall_back_to_english(lang):
    # Don't fall back to English if the requested language is among the following:
    # - Chinese
    # - Japanese
    # - Korean
    return lang != "zh" and lang != "ja" and lang != "ko"


def _full_locale(lang, script, region):
    if script is not None:
        if region is not None:
            return "%s_%s_%s" % (lang, script, region)
        else:
            return "%s_%s" % (lang, script)
    elif region is not None:
        return "%s_%s" % (lang, region)
    else:
        return lang


def _lang_keys(lang, script, region):
    """Return the language keys to look for, best match first."""
    keys = []
    full_locale = _full_locale(lang, script, region)
    # Check if we should map this to a different locale.
    if full_locale in _LOCALE_NORMALIZATION_MAP:
        keys.append(_LOCALE_NORMALIZATION_MAP[full_locale])
    # First look for the full locale
    keys.append(full_locale)
    # Then look for lang, script as a combination
    if script is not None:
        keys.append("%s_%s" % (lang, script))
    # Next look for lang, region as a combination
    if region is not None:
        keys.append("%s_%s" % (lang, region))
    # Fall back to bare language code lookup
    keys.append(lang)
    # Possibly fall back to english
    if _may_fall_back_to_english(lang):
        keys.append("en")
    # Drop repeated keys: without a script, the full locale is also lang, region
    return [key for idx, key in enumerate(keys) if key not in keys[:idx]]


def _prefix_description_for_number(data, longest_prefix, numobj, lang, script=None, region=None):
    """Return a text description of a PhoneNumber for the given language.

    Arguments:
    data -- Prefix dictionary to lookup up number in.
    longest_prefix -- Length of the longest key in data.
    numobj -- The PhoneNumber object for which we want to get a text description.
    lang -- A 2-letter lowercase ISO 639-1 language code for the language in
                  which the description should be returned (e.g. "en")
    script -- A 4-letter titlecase (first letter uppercase, rest lowercase)
                  ISO script code as defined in ISO 15924, separated by an
                  underscore (e.g. "Hant")
    region --  A 2-letter uppercase ISO 3166-1 country code (e.g. "GB")

    Returns a text description in the given language code, for the given phone
    number's area, or an empty string if no description is available."""
    e164_num = format_number(numobj, PhoneNumberFormat.E164)
    if not e164_num.startswith(U_PLUS):  # pragma no cover
        # Can only hit this arm if there's an internal error in the rest of
        # the library
        raise Exception("Expect E164 number to start with +")
    # Each prefix present in the data maps language info to location name;
    # collect them from the longest (most specific) prefix to the shortest.
    langdicts = []
    for prefix_len in range(longest_prefix, 0, -1):
        prefix = e164_num[1:(1 + prefix_len)]
        if prefix in data:
            langdicts.append(data[prefix])
    # As in Java, the language is chosen first, and then the longest prefix
    # that has it: a longer prefix that only has a fallback language (such as
    # English) must not hide a shorter prefix in the requested language.
    for key in _lang_keys(lang, script, region):
        for langdict in langdicts:
            if key in langdict:
                return langdict[key]
    return U_EMPTY_STRING
