import os
from flask import Flask, request, jsonify

from config import Config
from models import db, Employee

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

# create upload folder
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

with app.app_context():
    db.create_all()


# -------------------------
# ADD USER
# -------------------------
@app.route("/employee", methods=["POST"])
def add_user():
    data = request.form

    file = request.files.get("photo")
    filename = None

    if file:
        filename = file.filename
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

    employee = Employee(
        name=data.get("name"),
        designation=data.get("designation"),
        phone_number=data.get("phone_number"),
        photo=filename
    )

    db.session.add(employee)
    db.session.commit()

    return jsonify({"message": "Employee added", "id": employee.id})


# -------------------------
# GET ALL USERS
# -------------------------
@app.route("/employees", methods=["GET"])
def get_all_users():
    employees = Employee.query.all()

    return jsonify([
        {
            "id": e.id,
            "name": e.name,
            "designation": e.designation,
            "phone_number": e.phone_number,
            "photo": e.photo
        }
        for e in employees
    ])


# -------------------------
# GET SINGLE USER
# -------------------------
@app.route("/employee/<int:id>", methods=["GET"])
def get_single_user(id):
    e = Employee.query.get_or_404(id)

    return jsonify({
        "id": e.id,
        "name": e.name,
        "designation": e.designation,
        "phone_number": e.phone_number,
        "photo": e.photo
    })


# -------------------------
# EDIT USER
# -------------------------
@app.route("/employee/<int:id>", methods=["PUT"])
def edit_user(id):
    e = Employee.query.get_or_404(id)
    data = request.form

    e.name = data.get("name", e.name)
    e.designation = data.get("designation", e.designation)
    e.phone_number = data.get("phone_number", e.phone_number)

    file = request.files.get("photo")
    if file:
        filename = file.filename
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
        e.photo = filename

    db.session.commit()

    return jsonify({"message": "Employee updated"})


# -------------------------
# DELETE USER
# -------------------------
@app.route("/employee/<int:id>", methods=["DELETE"])
def del_user(id):
    e = Employee.query.get_or_404(id)

    db.session.delete(e)
    db.session.commit()

    return jsonify({"message": "Employee deleted"})


# -------------------------
# RUN APP
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)