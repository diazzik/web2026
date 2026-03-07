from flask import Flask, request, render_template, make_response, redirect, url_for

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/request-data/')
def request_data():
    return render_template('request_data.html')

@app.route('/request-headers/')
def request_headers():
    return render_template('request_headers.html', headers=request.headers)

@app.route('/request-cookies/')
def request_cookies():
    response = make_response(render_template('request_cookies.html', cookies=request.cookies))
    if not request.cookies.get('test_cookie'):
        response.set_cookie('test_cookie', 'test_value', max_age=3600)
    return response

@app.route('/login-form/', methods=['GET', 'POST'])
def login_form():
    form_data = None
    if request.method == 'POST':
        form_data = request.form
    return render_template('login_form.html', form_data=form_data)

@app.route('/phone-check/', methods=['GET', 'POST'])
def phone_check():
    result = None
    error = None
    phone_number = ''
    
    if request.method == 'POST':
        phone_number = request.form.get('phone', '')
        
        is_valid, error_type, formatted_number = validate_phone(phone_number)
        
        if is_valid:
            result = formatted_number
        else:
            error = error_type
    
    return render_template('phone_check.html', result=result, error=error,phone_number=phone_number)

def validate_phone(phone):
    import re
    
    allowed_chars = set('0123456789+ ()-.')
    if not all(c in allowed_chars for c in phone):
        return False, 'Недопустимый ввод. В номере телефона встречаются недопустимые символы.', None
    
    digits = re.sub(r'\D', '', phone)

    if phone.strip().startswith('+7') or phone.strip().startswith('8'):
        expected_digits = 11
    else:
        expected_digits = 10
    
    if len(digits) != expected_digits:
        return False, 'Недопустимый ввод. Неверное количество цифр.', None

    if len(digits) == 11:
        formatted = f"8-{digits[1:4]}-{digits[4:7]}-{digits[7:9]}-{digits[9:11]}"
    else:
        formatted = f"8-{digits[0:3]}-{digits[3:6]}-{digits[6:8]}-{digits[8:10]}"
    
    return True, None, formatted

if __name__ == '__main__':
    app.run(debug=True)