"""Container for the web app.

Reads os.environ, configures every module via its configure_*()
function, then builds and exposes the WSGI application for
Passenger / runserver / any WSGI host.

This is the only place (along with settings.py for Django-required
values) that reads from the OS environment.
"""

import os

from libs.utils import logging_util


def configure() -> None:
    """Wire shared values from the environment into each module."""

    logging_util.configure_logging_util(
        {
            "libs.utils.logging_util.server": os.environ.get(
                "NAMECHEAP_SERVER_NAME", "web"
            ),
            "libs.utils.logging_util.log.folder": os.environ.get(
                "NAMECHEAP_LOG_FOLDER", "./logs"
            ),
            "libs.utils.logging_util.log.backup.count": int(
                os.environ.get("NAMECHEAP_LOG_BACKUP_COUNT", "30")
            ),
        }
    )

    logging_util.log_info_message(
        "Container started",
        module="main",
        layer="container",
    )


os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE", "settings"
)
configure()

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
