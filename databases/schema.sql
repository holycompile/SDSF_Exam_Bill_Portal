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
    created_at timestamp default current_timestamp

);