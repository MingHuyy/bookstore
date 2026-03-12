-- BookStore Microservices — MySQL Init Script
-- Tạo toàn bộ 11 schemas cho các microservices

CREATE DATABASE IF NOT EXISTS customer_db  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS book_db      CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS cart_db      CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS order_db     CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS catalog_db   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS payment_db   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS ship_db      CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS comment_db   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS staff_db     CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS manager_db   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS recommend_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Cấp quyền cho user bookstore trên tất cả schemas
GRANT ALL PRIVILEGES ON customer_db.*  TO 'bookstore'@'%';
GRANT ALL PRIVILEGES ON book_db.*      TO 'bookstore'@'%';
GRANT ALL PRIVILEGES ON cart_db.*      TO 'bookstore'@'%';
GRANT ALL PRIVILEGES ON order_db.*     TO 'bookstore'@'%';
GRANT ALL PRIVILEGES ON catalog_db.*   TO 'bookstore'@'%';
GRANT ALL PRIVILEGES ON payment_db.*   TO 'bookstore'@'%';
GRANT ALL PRIVILEGES ON ship_db.*      TO 'bookstore'@'%';
GRANT ALL PRIVILEGES ON comment_db.*   TO 'bookstore'@'%';
GRANT ALL PRIVILEGES ON staff_db.*     TO 'bookstore'@'%';
GRANT ALL PRIVILEGES ON manager_db.*   TO 'bookstore'@'%';
GRANT ALL PRIVILEGES ON recommend_db.* TO 'bookstore'@'%';

FLUSH PRIVILEGES;
