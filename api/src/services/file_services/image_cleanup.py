import logging
import time

import config
from routes.site import cleanup_images

while True:
    try:
        cleanup_images()
    except Exception:
        logging.exception('Hosted image cleanup failed')
    time.sleep(config.IMAGE_CLEANUP_SECONDS)
