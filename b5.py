# input
# API sử dụng phương thức DELETE với endpoint
# order_id là tham số
# Output
# Mọi phản hồi của API, dù thành công hay thất bại, đều phải có cùng một cấu trúc JSON gồm 6 trường:
# statusCode: Mã trạng thái HTTP.
# message: Thông báo kết quả xử lý.
# data: Dữ liệu trả về khi xử lý thành công, nếu lỗi sẽ là null.
# error: Nội dung lỗi, nếu thành công sẽ là null.
# timestamp: Thời điểm hệ thống trả về phản hồi.
# path: Đường dẫn API mà client đã gọi.

# Client gửi yêu cầu DELETE /orders/{order_id} đến FastAPI.
# FastAPI tiếp nhận request và kiểm tra dữ liệu đầu vào.
# Nếu dữ liệu không hợp lệ, RequestValidationError được phát sinh và Global Validation Handler sẽ trả về response JSON gồm 6 trường.
# Nếu dữ liệu hợp lệ, hệ thống tìm kiếm đơn hàng theo order_id.
# Nếu không tìm thấy đơn hàng, chương trình phát sinh HTTPException(404) và Global HTTP Handler trả về phản hồi lỗi theo định dạng chuẩn.
# Nếu tìm thấy đơn hàng nhưng trạng thái là DELIVERED, chương trình phát sinh HTTPException(400) và Global HTTP Handler tiếp tục chuẩn hóa dữ liệu phản hồi.
# Nếu đơn hàng đang ở trạng thái PENDING, hệ thống cập nhật trạng thái thành CANCELLED và trả về phản hồi thành công theo đúng cấu trúc JSON đã quy định.
# Nếu trong bất kỳ bước nào xuất hiện lỗi hệ thống ngoài dự kiến, Global Exception Handler sẽ bắt lỗi và trả về mã lỗi 500 Internal Server Error với đầy đủ 6 trường: statusCode, message, data, error, timestamp và path.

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
