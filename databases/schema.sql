create table if not exists admin(
    id int auto_increment primary key,
    username varchar(50) not null unique,
    password varchar(50) not null,
    created_at timestamp default current_timestamp
);

create table if not exists faculty(
    id int auto_increment primary key,
    username varchar(50) not null unique,
    password varchar(50) not null,
    name varchar(50) not null,
    designation varchar(50) not null,
    mobile_no varchar(15) not null,
    email_id varchar(50) not null,
    address varchar(50),
    enrollment_no varchar(50),
    created_at timestamp default current_timestamp

);


create table if not exists bank_details(
    faculty_id int auto_increment primary key,
    ac_no varchar(60) not null,
    ifsc varchar(60) not null,
    bank_name varchar(50) not null,
    pan varchar(50)
);

-- bills : parent table
create table if not exists bills(
    bill_id int auto_increment primary key,

    faculty_id int not null,
    month varchar(50),
    year varchar(50),
    programme varchar(100),
    branch varchar(100),
    sem varchar(20),
    subject varchar(100),
    exam_name varchar(150),
    grand_total decimal(10, 2) not null default 0.00,
    amount_in_words varchar(300),
    
    foreign key (faculty_id) references faculty(id)
);

-- bill_details : child table
create table if not exists bill_details(
    bill_details_id int auto_increment primary key,
    
    bill_id int not null,
    paper_code varchar(50) not null,
    no_of_candidates int not null default 0,
    no_of_absentees int not null default 0,
    books_examined int not null default 0,
    qp_sets int not null default 1,
    qp_rate decimal(10, 2) not null default 0.00,
    qp_amount decimal(10, 2) not null default 0.00,
    eval_rate decimal(10, 2) not null default 0.00,
    eval_amount decimal(10, 2) not null default 0.00,
    row_total decimal(10, 2) not null default 0.00,

    foreign key (bill_id) references bills(bill_id) on delete cascade
);