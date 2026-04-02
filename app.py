from flask import Flask, request, jsonify

app = Flask(__name__)

# --- Helper Functions ---

def calculate_isbn10_check(isbn9):
    total = sum(int(digit) * (10 - i) for i, digit in enumerate(isbn9))
    remainder = total % 11
    check = (11 - remainder) % 11
    return 'X' if check == 10 else str(check)

def validate_isbn10(isbn):
    isbn = isbn.replace("-", "").replace(" ", "")
    if len(isbn) != 10: return False
    try:
        total = sum((10 - i) * (10 if char == 'X' else int(char)) 
                    for i, char in enumerate(isbn))
        return total % 11 == 0
    except ValueError:
        return False

def convert_to_isbn13(isbn10):
    if not validate_isbn10(isbn10): return None
    base = "978" + isbn10[:-1]
    total = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(base))
    check = (10 - (total % 10)) % 10
    return base + str(check)

def validate_isbn13(isbn13):
    isbn13 = isbn13.replace("-", "").replace(" ", "")
    if len(isbn13) != 13 or not isbn13.isdigit(): return False
    total = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(isbn13))
    return total % 10 == 0

# --- API Endpoints ---

@app.route('/isbn10/check-digit', methods=['POST'])
def get_isbn10_check():
    data = request.get_json()
    isbn = data.get('isbn', '').replace("-", "")
    if len(isbn) < 9:
        return jsonify({"error": "Provide at least 9 digits"}), 400
    
    check_digit = calculate_isbn10_check(isbn[:9])
    return jsonify({"input_isbn": isbn, "computed_check_digit": check_digit})

@app.route('/isbn10/validate', methods=['POST'])
def api_validate_isbn10():
    data = request.get_json()
    isbn = data.get('isbn', '')
    is_valid = validate_isbn10(isbn)
    return jsonify({"input_isbn": isbn, "valid": is_valid})

@app.route('/isbn10/to-isbn13', methods=['POST'])
def api_convert():
    data = request.get_json()
    isbn = data.get('isbn', '')
    converted = convert_to_isbn13(isbn)
    if not converted:
        return jsonify({"error": "Invalid ISBN-10 provided"}), 400
    return jsonify({"input_isbn": isbn, "converted_isbn13": converted})

@app.route('/isbn13/validate', methods=['POST'])
def api_validate_isbn13():
    data = request.get_json()
    isbn = data.get('isbn', '')
    is_valid = validate_isbn13(isbn)
    return jsonify({"input_isbn": isbn, "valid": is_valid})

if __name__ == '__main__':
    app.run(debug=True)
