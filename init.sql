CREATE TABLE rooms (
      id SERIAL PRIMARY KEY, name VARCHAR(100) NOT NULL, capacity INTEGER
);

CREATE TABLE bookings (
      id SERIAL PRIMARY KEY, room_id INTEGER REFERENCES rooms(id), user_name VARCHAR(100), start_time TIMESTAMP, end_time TIMESTAMP
);

INSERT INTO rooms (name, capacity) VALUES 
('Переговорная №1', 5),
('Переговорная №2', 5),
('Переговорная №3', 5),
('Переговорная №4', 5),
('Переговорная №5', 5);
