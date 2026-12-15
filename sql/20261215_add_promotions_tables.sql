
CREATE TABLE sales_promotions (
    promotion_id CHAR(36) NOT NULL,

    code CHAR(32) NULL,
    name CHAR(128) NOT NULL,
    description TEXT NULL,

    condition_type ENUM(
        'products',
        'order_amount',
        'none'
    ) NOT NULL DEFAULT 'products',

    minimum_order_amount DECIMAL(14,2)
        NOT NULL DEFAULT 0.00,

    benefit_type ENUM(
        'product',
        'order_discount'
    ) NOT NULL DEFAULT 'product',

    discount_type ENUM(
        'none',
        'percent',
        'amount'
    ) NOT NULL DEFAULT 'none',

    discount_value DECIMAL(14,2)
        NOT NULL DEFAULT 0.00,

    priority INT NOT NULL DEFAULT 0,
    is_stackable TINYINT(1) UNSIGNED NOT NULL DEFAULT 0,

    activation_type ENUM(
        'automatic',
        'code'
    ) NOT NULL DEFAULT 'automatic',

    activation_code VARCHAR(64) NOT NULL DEFAULT '',

    start_date DATE NOT NULL,
    end_date DATE NOT NULL,


    status ENUM(
        'active',
        'inactive'
    ) NOT NULL DEFAULT 'active',

    created_by CHAR(36) NULL,
    updated_by CHAR(36) NULL,

    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,

    PRIMARY KEY (promotion_id),

    UNIQUE KEY uk_sales_promotions_code (code),

    KEY idx_sales_promotions_status (status),
    KEY idx_sales_promotions_dates (start_date, end_date),
    KEY idx_sales_promotions_priority (priority),
    KEY idx_sales_promotions_condition (condition_type),
    KEY idx_sales_promotions_benefit (benefit_type)
);

CREATE TABLE sales_promotions_branches (
    promotion_id CHAR(36) NOT NULL,
    branch_id    CHAR(36) NOT NULL,

    status ENUM('active', 'inactive') NOT NULL DEFAULT 'active',

    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,

    PRIMARY KEY (promotion_id, branch_id),

    KEY idx_sales_promotions_branches_branch (branch_id)
);

CREATE TABLE sales_promotions_schedules (
    schedule_id CHAR(36) NOT NULL,
    promotion_id CHAR(36) NOT NULL,

    day_of_week TINYINT UNSIGNED NULL,

    start_time TIME NOT NULL,
    end_time TIME NOT NULL,

    status ENUM(
        'active',
        'inactive'
    ) NOT NULL DEFAULT 'active',

    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,

    PRIMARY KEY (schedule_id),

    KEY idx_sales_promotions_schedules_promotion (
        promotion_id
    ),

    KEY idx_sales_promotions_schedules_day (
        day_of_week
    ),

    CONSTRAINT fk_sales_promotions_schedules_promotion
        FOREIGN KEY (promotion_id)
        REFERENCES sales_promotions (promotion_id)
        ON DELETE CASCADE
);

CREATE TABLE sales_promotions_required_products (
    promotion_id CHAR(36) NOT NULL,
    product_id   CHAR(36) NOT NULL,
    measure_id   CHAR(36) NOT NULL,

    quantity DOUBLE NOT NULL DEFAULT 1,

    status ENUM('active','inactive')
        NOT NULL DEFAULT 'active',

    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,

    PRIMARY KEY (
        promotion_id,
        product_id,
        measure_id
    ),

    KEY idx_sales_promotions_required_product (product_id),
    KEY idx_sales_promotions_required_measure (measure_id)
);

CREATE TABLE sales_promotions_benefit_products (
    promotion_id CHAR(36) NOT NULL,

    product_id CHAR(36) NOT NULL,
    measure_id CHAR(36) NOT NULL,

    quantity DOUBLE NOT NULL DEFAULT 1,

    discount_type ENUM(
        'percent',
        'amount',
        'fixed_price'
    ) NOT NULL DEFAULT 'percent',

    discount_value DECIMAL(14,2)
        NOT NULL DEFAULT 100.00,

    status ENUM(
        'active',
        'inactive'
    ) NOT NULL DEFAULT 'active',

    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,

    PRIMARY KEY (
        promotion_id,
        product_id,
        measure_id
    ),

    KEY idx_sales_promotions_benefit_product (product_id),
    KEY idx_sales_promotions_benefit_measure (measure_id)
);


CREATE TABLE sales_documents_promotions (
    document_id CHAR(36) NOT NULL,
    promotion_id CHAR(36) NOT NULL,

    code CHAR(32) NULL,
    name VARCHAR(128) NOT NULL,

    activation_type ENUM(
        'automatic',
        'code'
    ) NOT NULL DEFAULT 'automatic',

    activation_code VARCHAR(64)
        NOT NULL DEFAULT '',

    condition_type ENUM(
        'products',
        'order_amount',
        'none'
    ) NOT NULL DEFAULT 'products',

    minimum_order_amount DECIMAL(14, 2)
        NOT NULL DEFAULT 0.00,

    benefit_type ENUM(
        'product',
        'order_discount',
        'free_shipping'
    ) NOT NULL DEFAULT 'product',

    discount_type ENUM(
        'none',
        'percent',
        'amount'
    ) NOT NULL DEFAULT 'none',

    discount_value DECIMAL(14, 2)
        NOT NULL DEFAULT 0.00,

    discount_amount DECIMAL(14, 2)
        NOT NULL DEFAULT 0.00,

    created_at TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (
        document_id,
        promotion_id
    ),

    CONSTRAINT fk_sales_documents_promotions_document
        FOREIGN KEY (document_id)
        REFERENCES sales_documents (document_id)
        ON DELETE CASCADE
) ENGINE=INNODB DEFAULT CHARSET=UTF8;

CREATE TABLE sales_documents_promotions_products (
    document_id CHAR(36) NOT NULL,
    promotion_id CHAR(36) NOT NULL,
    product_id CHAR(36) NOT NULL,
    measure_id CHAR(36) NOT NULL,

    role ENUM(
        'required',
        'benefit'
    ) NOT NULL,

    quantity DOUBLE NOT NULL DEFAULT 0,

    price DECIMAL(14, 2)
        NOT NULL DEFAULT 0.00,

    discount_type ENUM(
        'none',
        'percent',
        'amount',
        'fixed_price'
    ) NOT NULL DEFAULT 'none',

    discount_value DECIMAL(14, 2)
        NOT NULL DEFAULT 0.00,

    discount_amount DECIMAL(14, 2)
        NOT NULL DEFAULT 0.00,

    created_at TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (
        document_id,
        promotion_id,
        product_id,
        measure_id,
        role
    ),

    CONSTRAINT fk_sales_documents_promotions_products_document
        FOREIGN KEY (document_id)
        REFERENCES sales_documents (document_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_sales_documents_promotions_products_measure
        FOREIGN KEY (product_id, measure_id)
        REFERENCES products_measures (
            product_id,
            measure_id
        )
) ENGINE=INNODB DEFAULT CHARSET=UTF8;


CREATE TABLE shopping_carts_promotions (
    cart_id CHAR(36) NOT NULL,
    promotion_id CHAR(36) NOT NULL,

    code CHAR(32) NULL,
    name CHAR(128) NOT NULL,

    condition_type ENUM(
        'products',
        'order_amount',
        'none'
    ) NOT NULL DEFAULT 'products',

    minimum_order_amount DECIMAL(14, 2)
        NOT NULL DEFAULT 0.00,

    benefit_type ENUM(
        'product',
        'order_discount'
    ) NOT NULL DEFAULT 'product',

    discount_type ENUM(
        'none',
        'percent',
        'amount'
    ) NOT NULL DEFAULT 'none',

    discount_value DECIMAL(14, 2)
        NOT NULL DEFAULT 0.00,

    discount_amount DECIMAL(14, 2)
        NOT NULL DEFAULT 0.00,

    created_at TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (
        cart_id,
        promotion_id
    ),

    CONSTRAINT fk_shopping_carts_promotions_cart
        FOREIGN KEY (cart_id)
        REFERENCES shopping_carts (cart_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_shopping_carts_promotions_promotion
        FOREIGN KEY (promotion_id)
        REFERENCES sales_promotions (promotion_id)
) ENGINE=INNODB DEFAULT CHARSET=UTF8;

CREATE TABLE shopping_carts_promotions_products (
    cart_id CHAR(36) NOT NULL,
    promotion_id CHAR(36) NOT NULL,
    product_id CHAR(36) NOT NULL,
    measure_id CHAR(36) NOT NULL,

    role ENUM(
        'required',
        'benefit'
    ) NOT NULL,

    quantity DOUBLE NOT NULL DEFAULT 0,
    price DECIMAL(14, 2) NOT NULL DEFAULT 0.00,

    discount_type ENUM(
        'none',
        'percent',
        'amount',
        'fixed_price'
    ) NOT NULL DEFAULT 'none',

    discount_value DECIMAL(14, 2)
        NOT NULL DEFAULT 0.00,

    discount_amount DECIMAL(14, 2)
        NOT NULL DEFAULT 0.00,

    created_at TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (
        cart_id,
        promotion_id,
        product_id,
        measure_id,
        role
    ),

    CONSTRAINT fk_shopping_carts_promotions_products_cart
        FOREIGN KEY (cart_id)
        REFERENCES shopping_carts (cart_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_shopping_carts_promotions_products_promotion
        FOREIGN KEY (promotion_id)
        REFERENCES sales_promotions (promotion_id),

    CONSTRAINT fk_shopping_carts_promotions_products_measure
        FOREIGN KEY (product_id, measure_id)
        REFERENCES products_measures (product_id, measure_id)
) ENGINE=INNODB DEFAULT CHARSET=UTF8;

CREATE TABLE `shopping_carts_promotions_codes` (
    `cart_id` CHAR(36) NOT NULL DEFAULT '',
    `promotion_id` CHAR(36) NOT NULL DEFAULT '',
    `activation_code` VARCHAR(64) NOT NULL DEFAULT '',

    `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (
        `cart_id`,
        `promotion_id`
    ),

    KEY `idx_shopping_carts_promotion_codes_code` (
        `activation_code`
    ),

    CONSTRAINT `fk_shopping_carts_promotion_codes_cart`
        FOREIGN KEY (`cart_id`)
        REFERENCES `shopping_carts` (`cart_id`)
        ON DELETE CASCADE,

    CONSTRAINT `fk_shopping_carts_promotion_codes_promotion`
        FOREIGN KEY (`promotion_id`)
        REFERENCES `sales_promotions` (`promotion_id`)
        ON DELETE CASCADE
) ENGINE=INNODB DEFAULT CHARSET=UTF8;