from fastapi import HTTPException

class HTTPExceptionError:
    @staticmethod
    def build(status_code:int,message:str):
        return HTTPException(
            status_code=status_code,detail=message
        )
