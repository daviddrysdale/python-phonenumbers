#!/usr/bin/env python
"""Unit tests for phonenumberutil.py"""

# Based on original Java code:
#     java/test/com/google/i18n/phonenumbers/PhoneNumberTest.java
# Copyright (C) 2009 The Libphonenumber Authors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
import threading
import unittest

from phonenumbers import PhoneNumber, CountryCodeSource, FrozenPhoneNumber, PhoneMetadata
from phonenumbers.util import to_long


class PhoneNumberTest(unittest.TestCase):
    """Tests for the Phonenumber.PhoneNumber object itself."""

    def setUp(self):
        pass

    def tearDown(self):
        pass

    def test_equal_simple_number(self):
        numberA = PhoneNumber()
        numberA.country_code = 1
        numberA.national_number = to_long(6502530000)
        numberB = PhoneNumber(country_code=1, national_number=6502530000)
        self.assertEqual(numberA, numberB)

    def test_equal_with_italian_leading_zero_set_to_default(self):
        numberA = PhoneNumber()
        numberA.country_code = 1
        numberA.national_number = to_long(6502530000)
        numberA.italian_leading_zero = False
        numberB = PhoneNumber()
        numberB.country_code = 1
        numberB.national_number = to_long(6502530000)
        # These should still be equal, since the default value for this field
        # is false.
        self.assertEqual(numberA, numberB)

    def test_equal_with_number_of_leading_zeros_set_to_default(self):
        # Python version extra test
        numberA = PhoneNumber(country_code=39, national_number=236618300, italian_leading_zero=True)
        numberB = PhoneNumber(country_code=39, national_number=236618300, italian_leading_zero=True,
                              number_of_leading_zeros=1)
        # These should be equal, since the default value for this field is 1.
        self.assertEqual(numberA, numberB)
        self.assertEqual(hash(FrozenPhoneNumber(numberA)), hash(FrozenPhoneNumber(numberB)))
        numberB.number_of_leading_zeros = 2
        self.assertNotEqual(numberA, numberB)

    def test_effective_number_of_leading_zeros(self):
        # Python version extra test
        number = PhoneNumber(country_code=39, national_number=236618300, italian_leading_zero=True)
        self.assertIsNone(number.number_of_leading_zeros)
        self.assertEqual(1, number.effective_number_of_leading_zeros())
        number.number_of_leading_zeros = 0
        self.assertEqual(0, number.effective_number_of_leading_zeros())
        number.number_of_leading_zeros = 2
        self.assertEqual(2, number.effective_number_of_leading_zeros())
        self.assertEqual(2, FrozenPhoneNumber(number).effective_number_of_leading_zeros())
        number.clear()
        self.assertEqual(1, number.effective_number_of_leading_zeros())

    def test_equal_with_country_code_source_set(self):
        numberA = PhoneNumber()
        numberA.raw_input = "+1 650 253 00 00"
        numberA.country_code_source = CountryCodeSource.FROM_NUMBER_WITH_PLUS_SIGN
        numberB = PhoneNumber()
        numberB.raw_input = "+1 650 253 00 00"
        numberB.country_code_source = CountryCodeSource.FROM_NUMBER_WITH_PLUS_SIGN
        self.assertEqual(numberA, numberB)

    def test_non_equal_with_italian_leading_zero_set(self):
        numberA = PhoneNumber()
        numberA.country_code = 1
        numberA.national_number = to_long(6502530000)
        numberA.italian_leading_zero = True
        numberB = PhoneNumber()
        numberB.country_code = 1
        numberB.national_number = to_long(6502530000)
        self.assertNotEqual(numberA, numberB)

    def test_non_equal_with_differing_raw_input(self):
        numberA = PhoneNumber()
        numberA.country_code = 1
        numberA.national_number = to_long(6502530000)
        numberA.raw_input = "+1 650 253 00 00"
        numberA.country_code_source = CountryCodeSource.FROM_NUMBER_WITH_PLUS_SIGN
        numberB = PhoneNumber()
        # Although these numbers would pass an isNumberMatch test, they are
        # not considered "equal" as objects, since their raw input is
        # different.
        numberB.country_code = 1
        numberB.national_number = to_long(6502530000)
        numberB.raw_input = "+1-650-253-00-00"
        numberB.country_code_source = CountryCodeSource.FROM_NUMBER_WITH_PLUS_SIGN
        self.assertNotEqual(numberA, numberB)
        # Python-specific: Force a test of __ne__() method
        self.assertTrue(numberA != numberB)

    def test_non_equal_with_preferred_dcc_default(self):
        numberA = PhoneNumber()
        numberA.country_code = 1
        numberA.national_number = to_long(6502530000)
        numberA.preferred_domestic_carrier_code = ""
        numberB = PhoneNumber()
        numberB.country_code = 1
        numberB.national_number = to_long(6502530000)
        self.assertNotEqual(numberA, numberB)

    def test_equal_with_preferred_dcc_set(self):
        numberA = PhoneNumber()
        numberA.country_code = 1
        numberA.national_number = to_long(6502530000)
        numberA.preferred_domestic_carrier_code = ""
        numberB = PhoneNumber()
        numberB.country_code = 1
        numberB.national_number = to_long(6502530000)
        numberB.preferred_domestic_carrier_code = ""
        self.assertEqual(numberA, numberB)

    def test_equal_other_objects(self):
        # Python-specific extra tests for equality against other types
        numberA = PhoneNumber()
        numberA.country_code = 1
        numberA.national_number = to_long(6502530000)
        numberA.preferred_domestic_carrier_code = ""
        self.assertNotEqual(numberA, None)
        self.assertNotEqual(numberA, "")
        self.assertNotEqual(numberA, "+16502530000")
        self.assertNotEqual(numberA, to_long(6502530000))

    def testMergeFrom(self):
        # Python version extra test
        full_number = PhoneNumber(country_code=44, national_number=7912345678, extension=123,
                                  italian_leading_zero=True, number_of_leading_zeros=3,
                                  raw_input="+440007912345678 ext 123",
                                  country_code_source=CountryCodeSource.FROM_NUMBER_WITH_PLUS_SIGN,
                                  preferred_domestic_carrier_code="7912")
        other = PhoneNumber()
        other.merge_from(full_number)
        self.assertEqual(other, full_number)

    def testReprIncludesRawInput(self):
        # Python version extra test: __repr__ is constructor-shaped, so it
        # must include every field that __eq__ compares, including raw_input,
        # otherwise eval(repr(number)) is not equal to number.
        full_number = PhoneNumber(country_code=44, national_number=7912345678, extension=123,
                                  italian_leading_zero=True, number_of_leading_zeros=3,
                                  raw_input="+440007912345678 ext 123",
                                  country_code_source=CountryCodeSource.FROM_NUMBER_WITH_PLUS_SIGN,
                                  preferred_domestic_carrier_code="7912")
        self.assertEqual(eval(repr(full_number)), full_number)
        frozen_number = FrozenPhoneNumber(full_number)
        self.assertEqual(eval(repr(frozen_number)), frozen_number)
        self.assertNotIn("raw_input", repr(PhoneNumber(country_code=44,
                                                       national_number=7912345678)))

    def testCopyFrozenPhoneNumber(self):
        original = FrozenPhoneNumber(country_code=39, national_number=236618300,
                                     italian_leading_zero=True, extension="012")
        copied = FrozenPhoneNumber(original)
        self.assertIsNot(copied, original)
        self.assertEqual(copied, original)
        self.assertEqual(hash(copied), hash(original))
        with self.assertRaises(TypeError):
            copied.country_code = 44

    def testFrozenPhoneNumber(self):
        # Python version extra tests
        gb_mobile = PhoneNumber(country_code=44, national_number=7912345678)
        it_number = PhoneNumber(country_code=39, national_number=236618300, italian_leading_zero=True)
        frozen_gb_mobile1 = FrozenPhoneNumber(country_code=44, national_number=7912345678)
        frozen_it_number1 = FrozenPhoneNumber(country_code=39, national_number=236618300, italian_leading_zero=True)
        frozen_gb_mobile2 = FrozenPhoneNumber(gb_mobile)
        frozen_it_number2 = FrozenPhoneNumber(it_number)
        self.assertEqual(frozen_gb_mobile1, gb_mobile)
        self.assertEqual(frozen_gb_mobile2, gb_mobile)
        self.assertEqual(frozen_gb_mobile1, frozen_gb_mobile2)
        self.assertEqual(frozen_it_number1, it_number)
        self.assertEqual(frozen_it_number2, it_number)
        self.assertEqual(frozen_it_number1, frozen_it_number2)
        self.assertEqual(hash(frozen_it_number1), hash(frozen_it_number2))
        self.assertNotEqual(hash(frozen_it_number1), hash(frozen_gb_mobile1))
        phonedict = {frozen_it_number1: 1, frozen_gb_mobile1: 2}
        self.assertEqual(phonedict[frozen_it_number1], 1)
        with self.assertRaises(TypeError):
            frozen_gb_mobile1.country_code = 12
        with self.assertRaises(TypeError):
            frozen_gb_mobile2.raw_input = ""
        with self.assertRaises(TypeError):
            frozen_gb_mobile1.clear()
        with self.assertRaises(TypeError):
            frozen_gb_mobile1.merge_from(frozen_it_number1)
        with self.assertRaises(TypeError):
            del frozen_gb_mobile1.country_code
        # Coverage test
        frozen_gb_mobile1._mutable = True
        del frozen_gb_mobile1.country_code

    def test_metadata_loader_can_retry_after_failure(self):
        cases = (
            ("ZZ_ERR", PhoneMetadata._region_available, PhoneMetadata._region_metadata,
             PhoneMetadata.register_region_loader,
             PhoneMetadata.metadata_for_region),
            ("ZZ_SERR", PhoneMetadata._short_region_available, PhoneMetadata._short_region_metadata,
             PhoneMetadata.register_short_region_loader,
             PhoneMetadata.short_metadata_for_region),
            (99991, PhoneMetadata._country_code_available, PhoneMetadata._country_code_metadata,
             PhoneMetadata.register_nongeo_region_loader,
             PhoneMetadata.metadata_for_nongeo_region),
        )
        for key, avail, metadata_by_key, register, fetch in cases:
            calls = []
            metadata = object()

            def loader(loader_key):
                calls.append(loader_key)
                if len(calls) == 1:
                    raise RuntimeError("metadata load failed")
                metadata_by_key[loader_key] = metadata

            self.assertIs(fetch(key, metadata), metadata)
            register(key, loader)
            try:
                with self.assertRaises(RuntimeError):
                    fetch(key)
                self.assertFalse(PhoneMetadata._metadata_lock.locked())
                self.assertIs(avail.get(key), loader)
                self.assertIs(fetch(key), metadata)
                self.assertIs(fetch(key), metadata)
                self.assertEqual(calls, [key, key])
            finally:
                avail.pop(key, None)
                metadata_by_key.pop(key, None)
                if PhoneMetadata._metadata_lock.locked():
                    PhoneMetadata._metadata_lock.release()

    def test_metadata_loader_runs_once_with_concurrent_readers(self):
        class ObservedLock(object):
            def __init__(self, lock):
                self.lock = lock
                self.contended = threading.Event()

            def acquire(self):
                if self.lock.locked():
                    self.contended.set()
                self.lock.acquire()

            def release(self):
                self.lock.release()

        cases = (
            ("ZZ_CONC", PhoneMetadata._region_available, PhoneMetadata._region_metadata,
             PhoneMetadata.register_region_loader, PhoneMetadata.metadata_for_region),
            ("ZZ_SCONC", PhoneMetadata._short_region_available, PhoneMetadata._short_region_metadata,
             PhoneMetadata.register_short_region_loader, PhoneMetadata.short_metadata_for_region),
            (99992, PhoneMetadata._country_code_available, PhoneMetadata._country_code_metadata,
             PhoneMetadata.register_nongeo_region_loader, PhoneMetadata.metadata_for_nongeo_region),
        )
        for key, avail, meta_map, register, fetch in cases:
            calls = []
            entered = threading.Event()
            release = threading.Event()

            original_lock = PhoneMetadata._metadata_lock
            lock = ObservedLock(original_lock)
            PhoneMetadata._metadata_lock = lock
            metadata = object()

            def loader(loader_key):
                calls.append(loader_key)
                entered.set()
                if not release.wait(5.0):
                    raise RuntimeError("test did not release the metadata loader")
                meta_map[loader_key] = metadata

            register(key, loader)
            results = [None, None]
            workers = []

            def worker(index):
                results[index] = fetch(key)

            try:
                first = threading.Thread(target=worker, args=(0,))
                first.start()
                workers.append(first)
                self.assertTrue(entered.wait(5.0))
                second = threading.Thread(target=worker, args=(1,))
                second.start()
                workers.append(second)
                self.assertTrue(lock.contended.wait(5.0))
                release.set()
                for thread in workers:
                    thread.join(5.0)
                    self.assertFalse(thread.is_alive())
                self.assertEqual(calls, [key])
                self.assertEqual(results, [metadata, metadata])
                self.assertIsNone(avail.get(key))
            finally:
                release.set()
                for thread in workers:
                    thread.join(5.0)
                PhoneMetadata._metadata_lock = original_lock
                avail.pop(key, None)
                meta_map.pop(key, None)

    def test_load_all_serializes_metadata_loads(self):
        observed_locked = []
        reg_key = "ZZ_ALL"
        cc_key = 99993

        def reg_loader(k):
            observed_locked.append((k, PhoneMetadata._metadata_lock.locked()))
            PhoneMetadata._region_metadata[k] = "reg-ok"

        def cc_loader(k):
            observed_locked.append((k, PhoneMetadata._metadata_lock.locked()))
            PhoneMetadata._country_code_metadata[k] = "cc-ok"

        orig_region_avail = PhoneMetadata._region_available
        orig_cc_avail = PhoneMetadata._country_code_available
        PhoneMetadata._region_available = {reg_key: reg_loader, "ZZ_DONE": None}
        PhoneMetadata._country_code_available = {cc_key: cc_loader, 99994: None}
        try:
            PhoneMetadata.load_all()
            self.assertEqual(observed_locked, [(reg_key, True), (cc_key, True)])
            self.assertEqual(PhoneMetadata.metadata_for_region(reg_key), "reg-ok")
            self.assertEqual(PhoneMetadata.metadata_for_nongeo_region(cc_key), "cc-ok")
        finally:
            PhoneMetadata._region_available = orig_region_avail
            PhoneMetadata._country_code_available = orig_cc_avail
            PhoneMetadata._region_metadata.pop(reg_key, None)
            PhoneMetadata._country_code_metadata.pop(cc_key, None)
