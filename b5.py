from fastapi import FastAPI, HTTPException,status,Request
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
app = FastAPI()

orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"}
]
class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any] = None
    errors: Optional[Any] = None
    timestamp: str
    path: str
def response_base(status_code:int,message:str,data:Any = None,errors:Any = None,path:str = None):
    return BaseResponse(
        status_code= status_code,
        message=message,
        data=data,
        errors=errors,
        timestamp=datetime.now().isoformat(),
        path=path
    )
@app.delete("/orders/{order_id}")
def delete_order_by_id(order_id: int,request: Request):
    for item in orders_db:
        if item["id"] == order_id:
            item["status"] = "CANCELLED"
            return response_base(
                    status_code= status.HTTP_200_OK,
                    message="Success",
                    data=item,
                    errors=None,
                    path=request.url.path
                )
        if item["status"] == "DELIVERED":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="khong dc huy don da giao"
                )
    raise HTTPException (
        status_code=status.HTTP_404_NOT_FOUND,
        detail="order_id not found"
    )
@app.exception_handler(HTTPException)
def http_exception_handler(
    request: Request,
    exc: HTTPException
):
    response = response_base(status_code=exc.status_code,message="Failed", data=None,errors=exc.detail,path=request.url.path)

    return JSONResponse(
        status_code=exc.status_code,
        content=response.model_dump()
    )
@app.exception_handler(Exception)
def runtime_exception_handler(
    request: Request,
    exc: HTTPException
):
    response = response_base(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,message= "Internal Server Error",data=None,errors=str(exc),path=request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response.model_dump()
    )
@app.exception_handler(RequestValidationError)
def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    response = response_base(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Validation Failed",
        data=None,
        errors=exc.errors(),
        path=request.url.path
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=response.model_dump()
    )