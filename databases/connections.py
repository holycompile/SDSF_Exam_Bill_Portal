import os
from pathlib import Path
import pymysql
from dotenv import load_dotenv

try:
    import certifi
except ImportError:
    certifi = None

# Load variables from the root .env file without overriding deployed platform env vars
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=False)


def _resolve_ca_path():
    """Return a valid CA certificate path from env or certifi, if available."""
    ca_path = (os.getenv("TIDB_CA") or "").strip()
    if ca_path and ca_path != "<CA_PATH>" and Path(ca_path).is_file():
        return ca_path
    if certifi is not None:
        return certifi.where()
    return None


def get_connection():
    """Establish and return an SSL-verified PyMySQL connection to TiDB Cloud."""
    host = (os.getenv("TIDB_HOST") or "").strip()
    raw_port = (os.getenv("TIDB_PORT") or "").strip()
    try:
        port = int(raw_port) if raw_port else 4000
    except ValueError as exc:
        raise ValueError(f"Invalid TIDB_PORT value: {raw_port!r}") from exc
    user = (os.getenv("TIDB_USER") or "").strip()
    password = (os.getenv("TIDB_PASS") or os.getenv("TIDB_PASSWORD") or "").strip()
    database = (os.getenv("TIDB_DATABASE") or "").strip()

    missing = [
        name
        for name, val in (
            ("TIDB_HOST", host),
            ("TIDB_USER", user),
            ("TIDB_PASS", password),
            ("TIDB_DATABASE", database),
        )
        if not val
    ]
    if missing:
        raise ValueError(f"Missing required TiDB environment variables: {', '.join(missing)}")

    connect_kwargs = {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "database": database,
        "charset": "utf8mb4",
        "connect_timeout": 10,
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
        "cursorclass": pymysql.cursors.DictCursor,
    }
    ca_path = _resolve_ca_path()
    if ca_path:
        connect_kwargs["ssl_ca"] = ca_path

    return pymysql.connect(**connect_kwargs)


if __name__ == "__main__":
    print("Testing connection to TiDB Cloud...")
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT VERSION() AS tidb_version, DATABASE() AS current_db;")
            result = cursor.fetchone()
            print("Connected successfully to TiDB Cloud!")
            print("TiDB Version:", result["tidb_version"])
            print("Active Database:", result["current_db"])
    except Exception as error:
        print("Failed to connect to TiDB Cloud:")
        print(error)
        raise SystemExit(1)
    finally:
        if conn is not None:
            conn.close()
