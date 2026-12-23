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


create table if not exists program_details(
    faculty_id int primary key auto_increment,
    month varchar(50) ,
    year varchar(50),
    programme varchar(50),
    branch varchar(50),
    sem varchar(10),
    subject varchar(100)
) 