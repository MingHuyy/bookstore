# BookStore — Microservices Architecture

Hệ thống quản lý nhà sách được xây dựng trên kiến trúc **Microservices** sử dụng **Django REST Framework**, **PostgreSQL** và **RabbitMQ**.

---

## Kiến trúc tổng quan

```
                        ┌────────────────────────────────────────────────┐
                        │              API Gateway  :8000                │
                        │   (Single entry-point, proxy/routing layer)    │
                        └──────────────────┬─────────────────────────────┘
                                           │  REST
          ┌─────────────┬──────────────────┼───────────────────┬──────────────────────┐
          ▼             ▼                  ▼                   ▼                      ▼
   Customer       Book Service       Cart Service        Order Service         Catalog Service
   Service :8001    :8002              :8003               :8004                  :8005
     │               │                  │                    │
     │               │                  │           ┌────────┴──────────┐
     │               │                  │           │                   │
     │               │                  │     Payment Service     Ship Service
     │               │                  │          :8006              :8007
     │               │                  │
     └───────────────┴──────────────────┴──── Comment & Rate Service :8008
                                              Staff & Manager Service :8009

                    RabbitMQ (order.created event)
                         │
                         ▼
               Recommend AI Service :8010
               (Consumer + REST API)
```

---

## Danh sách Services & Ports

| Service               | Port | Database       | Mô tả                              |
|-----------------------|------|----------------|------------------------------------|
| API Gateway           | 8000 | SQLite (nội bộ)| Proxy/routing đến các service      |
| Customer Service      | 8001 | customer_db    | Quản lý khách hàng                 |
| Book Service          | 8002 | book_db        | Quản lý kho sách                   |
| Cart Service          | 8003 | cart_db        | Quản lý giỏ hàng                   |
| Order Service         | 8004 | order_db       | Xử lý đơn hàng                    |
| Catalog Service       | 8005 | catalog_db     | Phân loại danh mục sách            |
| Payment Service       | 8006 | payment_db     | Xử lý thanh toán                   |
| Ship Service          | 8007 | ship_db        | Quản lý vận chuyển                 |
| Comment & Rate Service| 8008 | comment_db     | Đánh giá và bình luận sách         |
| Staff Service         | 8009 | staff_db       | Quản lý nhân sự & phân quyền       |
| Recommend AI Service  | 8010 | recommend_db   | Gợi ý sách (Consumer RabbitMQ)     |
| Manager Service       | 8011 | manager_db     | Quản trị, phê duyệt, audit log     |

---

## Cài đặt & Khởi chạy

### Yêu cầu
- Docker Desktop >= 24
- Docker Compose >= 2.20

### Chạy toàn bộ hệ thống

```bash
docker compose up --build
```

### Chạy một service đơn lẻ

```bash
docker compose up --build customer-service
```

### Dừng hệ thống

```bash
docker compose down -v
```

---

## API Endpoints

Tất cả request đều đi qua **API Gateway** ở `http://localhost:8000`.

Pattern: `GET/POST/PUT/PATCH/DELETE http://localhost:8000/api/<service>/<path>`

### Customer Service

| Method | Endpoint                            | Mô tả                    |
|--------|-------------------------------------|--------------------------|
| GET    | /api/customers/                     | Danh sách khách hàng     |
| POST   | /api/customers/register/            | Đăng ký khách hàng mới   |
| GET    | /api/customers/{id}/                | Xem thông tin khách hàng |
| PUT    | /api/customers/{id}/                | Cập nhật toàn bộ         |
| PATCH  | /api/customers/{id}/                | Cập nhật một phần        |

### Book Service

| Method | Endpoint                            | Mô tả                       |
|--------|-------------------------------------|-----------------------------|
| GET    | /api/books/                         | Danh sách sách              |
| POST   | /api/books/                         | Thêm sách mới               |
| GET    | /api/books/{id}/                    | Chi tiết sách               |
| PUT    | /api/books/{id}/                    | Cập nhật sách               |
| PATCH  | /api/books/{id}/price/              | Cập nhật giá                |
| PATCH  | /api/books/{id}/stock/              | Điều chỉnh tồn kho          |

### Cart Service

| Method | Endpoint                                   | Mô tả                         |
|--------|--------------------------------------------|-------------------------------|
| GET    | /api/carts/{customer_id}/                  | Xem giỏ hàng                  |
| POST   | /api/carts/{customer_id}/items/            | Thêm sản phẩm vào giỏ         |
| PATCH  | /api/carts/{customer_id}/items/{item_id}/  | Cập nhật số lượng             |
| DELETE | /api/carts/{customer_id}/items/{item_id}/  | Xóa sản phẩm khỏi giỏ         |
| DELETE | /api/carts/{customer_id}/clear/            | Xóa toàn bộ giỏ hàng         |

### Order Service

| Method | Endpoint                              | Mô tả                          |
|--------|---------------------------------------|--------------------------------|
| POST   | /api/orders/                          | Tạo đơn hàng từ giỏ hàng       |
| GET    | /api/orders/{id}/                     | Theo dõi trạng thái đơn hàng   |
| PATCH  | /api/orders/{id}/status/              | Cập nhật trạng thái (nội bộ)   |
| GET    | /api/orders/customer/{customer_id}/   | Danh sách đơn hàng của khách   |

### Catalog Service

| Method | Endpoint                            | Mô tả                    |
|--------|-------------------------------------|--------------------------|
| GET    | /api/categories/                    | Cây danh mục             |
| POST   | /api/categories/                    | Tạo danh mục mới         |
| GET    | /api/categories/{id}/               | Chi tiết danh mục        |
| PUT    | /api/categories/{id}/               | Cập nhật danh mục        |
| DELETE | /api/categories/{id}/               | Vô hiệu hóa danh mục     |

### Payment Service

| Method | Endpoint                              | Mô tả                         |
|--------|---------------------------------------|-------------------------------|
| POST   | /api/payments/                        | Tạo giao dịch thanh toán      |
| GET    | /api/payments/{id}/                   | Trạng thái thanh toán         |
| PATCH  | /api/payments/{id}/confirm/           | Xác nhận thanh toán           |
| GET    | /api/payments/order/{order_id}/       | Thanh toán theo đơn hàng      |

### Ship Service

| Method | Endpoint                                   | Mô tả                        |
|--------|--------------------------------------------|------------------------------|
| POST   | /api/shipments/                            | Tạo đơn vận chuyển           |
| GET    | /api/shipments/{id}/                       | Chi tiết vận chuyển          |
| PATCH  | /api/shipments/{id}/status/                | Cập nhật trạng thái          |
| GET    | /api/shipments/order/{order_id}/           | Vận chuyển theo đơn hàng     |
| GET    | /api/shipments/track/{tracking_number}/    | Theo dõi bằng mã vận đơn     |

### Comment & Rate Service

| Method | Endpoint                                   | Mô tả                        |
|--------|--------------------------------------------|------------------------------|
| POST   | /api/reviews/                              | Thêm đánh giá sách           |
| GET    | /api/reviews/{id}/                         | Chi tiết đánh giá            |
| PATCH  | /api/reviews/{id}/                         | Chỉnh sửa đánh giá           |
| DELETE | /api/reviews/{id}/                         | Xóa đánh giá                 |
| GET    | /api/reviews/books/{book_id}/              | Đánh giá của một cuốn sách   |
| GET    | /api/reviews/books/{book_id}/summary/      | Thống kê điểm đánh giá       |

### Staff & Manager Service

| Method | Endpoint                                   | Mô tả                        |
|--------|--------------------------------------------|------------------------------|
| GET    | /api/staff/                                | Danh sách nhân viên          |
| POST   | /api/staff/                                | Thêm nhân viên               |
| GET    | /api/staff/{id}/                           | Thông tin nhân viên          |
| PATCH  | /api/staff/{id}/                           | Cập nhật thông tin           |
| GET    | /api/staff/departments/                    | Danh sách phòng ban          |
| POST   | /api/staff/departments/                    | Tạo phòng ban                |
| GET    | /api/staff/{id}/permissions/               | Quyền của nhân viên          |
| POST   | /api/staff/{id}/permissions/               | Thêm/cập nhật quyền          |

### Manager Service

| Method | Endpoint                                      | Mô tả                                 |
|--------|-----------------------------------------------|---------------------------------------|
| GET    | /api/managers/dashboard/                      | Tổng quan số liệu hệ thống            |
| GET    | /api/managers/                                | Danh sách quản lý                     |
| POST   | /api/managers/                                | Bổ nhiệm quản lý mới                 |
| GET    | /api/managers/{id}/                           | Thông tin quản lý                     |
| PATCH  | /api/managers/{id}/                           | Cập nhật thông tin                    |
| DELETE | /api/managers/{id}/deactivate/                | Huỷ quyền quản lý                    |
| GET    | /api/managers/{id}/activity/                  | Lịch sử hành động của quản lý        |
| GET    | /api/managers/approvals/                      | Danh sách yêu cầu phê duyệt          |
| POST   | /api/managers/approvals/                      | Tạo yêu cầu phê duyệt mới            |
| GET    | /api/managers/approvals/{id}/                 | Chi tiết yêu cầu                     |
| POST   | /api/managers/approvals/{id}/review/          | Phê duyệt / từ chối + tự động thực thi|

### Recommend AI Service

| Method | Endpoint                                   | Mô tả                        |
|--------|--------------------------------------------|------------------------------|
| GET    | /api/recommendations/{customer_id}/        | Sách gợi ý cho khách hàng    |
| POST   | /api/recommendations/{customer_id}/refresh/| Tính lại gợi ý               |
| GET    | /api/recommendations/popular/              | Sách bán chạy nhất           |

---

## Luồng nghiệp vụ chính: Mua sách

```
1. Khách đăng ký:
   POST /api/customers/register/

2. Xem sách:
   GET /api/books/
   GET /api/books/{id}/

3. Thêm vào giỏ:
   POST /api/carts/{customer_id}/items/
   → Cart Service gọi Book Service để kiểm tra tồn kho và lấy giá

4. Đặt hàng:
   POST /api/orders/
   → Order Service:
     a. Lấy giỏ hàng từ Cart Service
     b. Tạo Order + OrderItems
     c. Giảm tồn kho (Book Service)
     d. Xóa giỏ hàng (Cart Service)
     e. Publish event `order.created` lên RabbitMQ

5. Thanh toán (event-driven hoặc manual):
   POST /api/payments/

6. Vận chuyển:
   POST /api/shipments/
   GET  /api/shipments/track/{tracking_number}/

7. Gợi ý sách (tự động):
   → Recommend Service nhận event `order.created`
   → Cập nhật lịch sử mua hàng
   → Tính lại recommendations
   GET /api/recommendations/{customer_id}/
```

---

## Giao tiếp giữa các Services

| Loại       | Dùng khi                                               |
|------------|--------------------------------------------------------|
| REST API   | Truy vấn đồng bộ (Cart → Book, Order → Cart/Book)     |
| RabbitMQ   | Sự kiện bất đồng bộ (Order → Recommend/Payment/Ship)  |

### Topics RabbitMQ

| Routing Key    | Publisher      | Consumers                  |
|----------------|----------------|----------------------------|
| `order.created`| Order Service  | Recommend Service          |

---

## Công nghệ sử dụng

- **Django 4.2** + **Django REST Framework 3.14**
- **PostgreSQL 15** — mỗi service một database riêng
- **RabbitMQ 3** — message broker cho sự kiện bất đồng bộ
- **Docker Compose** — orchestration

---

## Quản lý RabbitMQ

Truy cập RabbitMQ Management UI: http://localhost:15672
- Username: `admin`
- Password: `admin123`
