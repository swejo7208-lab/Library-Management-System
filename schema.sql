create table if not exists books(
    id integer primary key autoincrement,
    title text not null,
    author text not null,
    isbn text unique,
    copies integer not null default 1
);

create table if not exists members(
    rollno integer primary key autoincrement,
    name text not null,
    email text unique,
    phone text
);

create table if not exists issues(
    id integer primary key autoincrement,
    book_id integer not null,
    member_id integer not null,
    issue_date text not null,
    due_date text not null,
    return_date text,
    foreign key(book_id) references books(id),
    foreign key(member_id)references members(id)
);