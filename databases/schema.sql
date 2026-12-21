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


create table if not exists amount(
	id int auto_increment primary key,
    question_paper_amt int,
    answer_books_amt int
);
