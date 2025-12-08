import os
from pathlib import Path

from flask import request, current_app, url_for

from utils.response import response


def upload_file():
    try:
        file = request.files.get("file")
        print(file.filename)
        resource = request.form.get("resource")
        object_id = request.form.get("objectId")
        sub_type = request.form.get("subType")
        BASE_DIR = Path(current_app.config["UPLOAD_FOLDER"])
        target_dir = BASE_DIR / resource / object_id / sub_type
        if not file or not resource or not object_id or not sub_type:
            return response(700100,400,'Bad Request')
        target_dir.mkdir(parents=True, exist_ok=True)

        file_path = target_dir / file.filename
        file.save(file_path)
        file_url = url_for('static', filename=f"{resource}/{object_id}/{sub_type}/{file.filename}", _external=False)
        for f in target_dir.iterdir():
            if f.is_file() and f.name != file.filename:
                try:
                    f.unlink()
                except Exception as e:
                    print(f"Failed to delete {f}: {e}")
        return response(700200,200,'Success', {'url' :  str(file_url)})
    except Exception as e:
        return response(700101, 505, 'Unknown Upload Error')

