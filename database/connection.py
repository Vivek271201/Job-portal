from mysql.connector import pooling

from config import settings


_pool = None


def _get_pool():
    global _pool

    if _pool is None:

        db_config = {
            "host": settings.DB_HOST,
            "port": settings.DB_PORT,
            "user": settings.DB_USER,
            "password": settings.DB_PASSWORD,
            "database": settings.DB_NAME,
        }

        # TiDB Cloud SSL/TLS configuration
        if settings.DB_SSL:

            db_config["ssl_verify_cert"] = True
            db_config["ssl_verify_identity"] = True

            if settings.DB_SSL_CA:
                db_config["ssl_ca"] = settings.DB_SSL_CA

        _pool = pooling.MySQLConnectionPool(
            pool_name="job_portal_pool",
            pool_size=5,
            **db_config,
        )

    return _pool


def get_connection():
    """
    Get a connection from the connection pool.
    The caller must call conn.close()
    after using the connection.
    """

    return _get_pool().get_connection()