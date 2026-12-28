from scanner_mobile import scan


def execute_scan(target):
    try:
        return scan(target)
    except Exception as error:
        return {"error": str(error)}
