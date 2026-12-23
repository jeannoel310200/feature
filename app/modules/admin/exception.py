from fastapi import HTTPException,status

class HTTPExceptionError:
    def _http_handler_error(status:status,message:str):
        raise HTTPException(
            status_code=status,detail=message
        )
