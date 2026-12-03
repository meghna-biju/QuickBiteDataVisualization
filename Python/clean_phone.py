import re

def clean_phone(number):
    if number is None: #no number
        return None
    number = re.sub(r"[\s()\-]", "", str(number)) #remove space and - and ()
    if number.startswith("+91"): #remove +91
        number = number[3:]
    elif number.startswith("0"): #remove leading 0s
        number = number[1:]
    if re.fullmatch(r"[0-9]{10}", number):# check if num is 10 digits
        return number
    return None

if __name__ == "__main__":
    test_cases = ["9 876543210","+91 98765-43210","09876543210","12345","N/A",0,"(+91) 7373373562"]
    for phone in test_cases:
        result = clean_phone(phone)
        print(f"{result}")

'''
The 4 test cases are :
    i. space in between the digits
    ii. +91 in the beginning
    iii. leading 0 in the beginning
    iv. less than 10 digits
The 2 edge cases I considered are:
    v. just 0 or N/A
    vi. number in brackets with +91 in the beginning
'''