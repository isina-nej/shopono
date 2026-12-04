"""Exact integer Iranian money conversions; accounting stays in IRR."""
import re
DIGITS=str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩","01234567890123456789")

def unsigned_amount(value):
    if type(value) is int:
        amount=value
    elif isinstance(value,str):
        text=value.translate(DIGITS)
        if not re.fullmatch(r"[0-9]{1,18}",text):
            raise ValueError("Expected integer amount without separators")
        amount=int(text)
    else:
        raise ValueError("Expected integer amount, not float or bool")
    if not 0<=amount<=999_999_999_999_999_999:
        raise ValueError("Amount outside supported range")
    return amount

def toman_to_rial(value):
    return unsigned_amount(unsigned_amount(value)*10)

def rial_to_toman(value):
    amount=unsigned_amount(value)
    whole,remainder=divmod(amount,10)
    # String output is lossless even when amount is not a multiple of ten.
    return str(whole)+(f".{remainder}" if remainder else "")
