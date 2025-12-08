from flask import Blueprint

from services.file_services.upload_file import upload_file

File_bp = Blueprint('File', __name__)

@File_bp.route('/', methods=['POST'])
def upload():
    return upload_file()