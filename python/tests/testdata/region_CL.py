"""Auto-generated file, do not edit by hand. CL metadata"""
from phonenumbers.phonemetadata import NumberFormat, PhoneNumberDesc, PhoneMetadata

PHONE_METADATA_CL = PhoneMetadata(id='CL', country_code=56, international_prefix='(?:0|123)0',
    general_desc=PhoneNumberDesc(national_number_pattern='12300\\d{6}', possible_length=(11,)),
    toll_free=PhoneNumberDesc(national_number_pattern='12300\\d{6}', example_number='12300123456', possible_length=(11,)),
    number_format=[NumberFormat(pattern='(\\d{4})(\\d{3})(\\d{4})', format='\\1 \\2 \\3', leading_digits_pattern=['1'])])
