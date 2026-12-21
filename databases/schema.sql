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


create table if not exists bank_and_course_details(
    faculty_id int auto_increment primary key,
    ac_no varchar(60) not null,
    ifsc varchar(60) not null,
    bank_name varchar(50) not null,
    pan varchar(50) not null,
    month varchar(20),
    year varchar(20),
    programme varchar(100),
    branch varchar(50),
    semester varchar(50),
    subject varchar(50),
    name_of_examination varchar(50)
);
