from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField 
from wtforms.validators import DataRequired, Length , Email, Regexp
from wtforms import ValidationError
import re
from flask_login import current_user
BLACKLISTED_USERNAMES = ['Password123$','Qwerty123!','Adminadmin1@','weLcome123!']
#form for register
def username_in_password(form, field):
    username = form.username.data
    password = field.data
    if username.lower() in password.lower():
        raise ValidationError('Password must not contain the username.')
def username_in_change_password(form, field):
    username = current_user.username
    password = field.data
    if username.lower() in password.lower():
        raise ValidationError('Password must not contain the username.')
def is_blacklisted_password(form, field):
    password = field.data
    if password in BLACKLISTED_USERNAMES:
        raise ValidationError('This password is too common. Please choose a different one.')
def repeated_characters(form, field):
    if field.data and re.compile(r'(.)\1{2,}').search(field.data):
        raise ValidationError('Password must not contain more than three identical characters in a row.')
    


class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=25),Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=10), Regexp(r'^(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%£+]).{10,}$', message="Password must contain at least one uppercase letter, one number and one special character."), username_in_password, is_blacklisted_password, repeated_characters])
    biography= StringField('Biography', validators=[DataRequired(),Length(max=100)])
    submit = SubmitField('Register')

class changePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired(), Length(min=10,message="Minimum of 10 chararcters"), Regexp(r'^(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%£+]).{10,}$', message="Password must contain at least one uppercase letter, one number and one special character."), repeated_characters,is_blacklisted_password, username_in_change_password])
    submit = SubmitField('Change Password')

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

