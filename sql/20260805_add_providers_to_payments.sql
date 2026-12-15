create table `sales_documents_delivery_addresses`(
	`document_id` char(36) primary key,
	`name` char(120) not null default '',
	`email` VARCHAR(254) NOT NULL DEFAULT '',
	`address_street` char(60) not null default '',
	`address_external_number` char(10) not null default '',
	`address_internal_number` char(10) not null default '',
	`neighborhood` char(60) default '',
	`state_id` char(36) NULL,
	`municipality_id` char(36) NULL,
	`locality_id` char(36) not null NULL,
	`zip` char(5) not null default '',
	`phone` char(10) not null default '',
	`references` VARCHAR(512) not null default '',
	`created_at` timestamp not null default '2000-01-01 00:00:00',
	`updated_at` timestamp not null default current_timestamp on update current_timestamp ,
	`status` enum('active', 'inactive') not null default 'active',
	index (`phone`),
	FOREIGN KEY (`document_id`) REFERENCES `sales_documents` (`document_id`) ON DELETE CASCADE
) engine=innodb default CHARSET=utf8;

ALTER TABLE `sales_documents_payments`
  ADD COLUMN `provider` VARCHAR(32) NOT NULL DEFAULT ''
    AFTER `exchange_rate`,
  ADD COLUMN `provider_order_id` VARCHAR(128) NULL DEFAULT NULL
    AFTER `provider`,
  ADD COLUMN `provider_transaction_id` VARCHAR(128) NULL DEFAULT NULL
    AFTER `provider_order_id`,
  ADD COLUMN `provider_status` VARCHAR(32) NOT NULL DEFAULT ''
    AFTER `provider_transaction_id`,
  ADD COLUMN `provider_data` JSON NULL
    AFTER `provider_status`;

UPDATE sales_documents_payments
SET provider_transaction_id = NULL
WHERE provider_transaction_id = '';

ALTER TABLE sales_documents_payments
ADD UNIQUE KEY uq_sales_payments_provider_transaction
(
    provider,
    provider_transaction_id
);


ALTER TABLE `sales_documents_payments`
  ADD KEY `idx_sales_payments_provider_order`
    (`provider`, `provider_order_id`);


INSERT INTO `categories` (
    `category_id`,
    `code`,
    `name`,
    `type`,
    `weight`,
    `status`,
    `created_at`,
    `updated_at`
) VALUES (
    'afd91e8d-6e40-4245-9f83-3c2676ed6e15',
    '0000',
    'Generico',
    'services',
    0,
    'active',
    '2026-07-14 17:31:28',
    '2026-07-14 17:31:28'
);

INSERT INTO `subcategories` (
    `subcategory_id`,
    `category_id`,
    `code`,
    `name`,
    `weight`,
    `status`,
    `created_at`,
    `updated_at`
) VALUES (
    'e8b2f447-0ced-4aba-ab95-37847b110769',
    'afd91e8d-6e40-4245-9f83-3c2676ed6e15',
    '0000',
    'Generica',
    0,
    'active',
    '2026-07-14 17:31:49',
    '2026-07-14 17:31:49'
);

INSERT INTO `products` (
    `product_id`,
    `brand_id`,
    `model_id`,
    `category_id`,
    `subcategory_id`,
    `external_reference`,
    `code`,
    `name`,
    `short_name`,
    `description`,
    `image`,
    `currency`,
    `type`,
    `has_units`,
    `is_imported`,
    `status`,
    `created_at`,
    `updated_at`
) VALUES (
    '2748181b-8b4f-4b55-986e-48c50e4f827e',
    'cda520cb-0970-4162-b8e9-4a59814c8110',
    'eedcdfa3-48e8-4f83-b9bf-dcefe8083247',
    'afd91e8d-6e40-4245-9f83-3c2676ed6e15',
    'e8b2f447-0ced-4aba-ab95-37847b110769',
    '68912e22-5163-11e8-a542-66d4b3ba2dec',
    'S0000',
    'Costo de envio',
    'Costo de envio',
    'Costo de envio',
    '',
    'mxn',
    'service',
    0,
    0,
    'inactive',
    '2026-07-14 17:37:06',
    '2026-07-14 18:37:48'
);


INSERT INTO `products_measures` (
    `product_id`,
    `measure_id`,
    `external_reference`,
    `equivalence`,
    `default`,
    `status`,
    `created_at`,
    `updated_at`
) VALUES (
    '2748181b-8b4f-4b55-986e-48c50e4f827e',
    '343fe49e-fc49-4405-8f96-7da3c9010d98',
    '0d1f75c0-516b-11e8-a542-66d4b3ba2dec',
    1,
    1,
    'active',
    NOW(),
    NOW()
);

INSERT INTO `products_taxes` (
    `product_id`,
    `tax_id`,
    `status`,
    `created_at`,
    `updated_at`
) VALUES (
    '2748181b-8b4f-4b55-986e-48c50e4f827e',
    'a7721f19-a9ca-4db4-bb6b-d396e7be5632',
    'active',
    NOW(),
    NOW()
);