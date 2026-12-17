import psycopg2
from flask import Flask, redirect, request

from config import db_name, host, password, port, user

app = Flask(__name__)

try:
    # подключение к бд 
    connection = psycopg2.connect(
        host=host,
        user=user,
        password=password,
        database=db_name,
        port=port
       
    )

    with connection.cursor() as cursor:
        cursor.execute("SELECT version();")
        print(f"Server version: {cursor.fetchone()}")
        
except psycopg2.Error as _ex:
    print("[INFO] Ошибка при работе с БД", _ex)
    
finally:
    if 'connection' in locals() and connection:
        connection.close()
        print("[INFO] Соединение закрыто")


@app.route("/book", methods = ["POST"])
def book():
    room_id = request.form.get('room_id')
    user_name = request.form.get('user_name')
    start_time = request.form.get('start_time')

    connection = psycopg2.connect(
        host=host, 
        user=user,
        password=password,
        database=db_name,
        port=port
    )
    with connection.cursor() as cursor:
        cursor.execute("INSERT INTO bookings (room_id, user_name, start_time) VALUES (%s, %s, %s);",
                       (room_id, user_name, start_time)
                       )

        connection.commit()
        connection.close()
        
    return redirect("/")


@app.route("/about")
def about():
      return "<h1>Тайлера сдесь нет</h1>"

@app.route("/")
def index():
    try:
        connection = psycopg2.connect(
            host=host, user=user, password=password, database=db_name, port=port
        )
    except psycopg2.Error as _ex:
        return "Ошибка подключения БД"

    # Получаем комнаты
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM rooms ORDER BY id;")
        rooms = cursor.fetchall()

    # Получаем брони
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT bookings.id, rooms.name, bookings.user_name, bookings.start_time 
            FROM bookings 
            JOIN rooms ON bookings.room_id = rooms.id 
            ORDER BY bookings.start_time;
        """)
        bookings = cursor.fetchall()
    
    connection.close()

    html = """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Переговорки</title>
        <style>
            body { font-family: 'Segoe UI', sans-serif; background-color: #f4f7f6; display: flex; justify-content: center; padding: 20px; }
            .container { background-color: #fff; padding: 30px; border-radius: 10px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); width: 100%; max-width: 800px; }
            h1 { text-align: center; color: #2c3e50; }
            h2 { color: #2c3e50; }
            table { width: 100%; border-collapse: collapse; margin-bottom: 20px; }
            th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background-color: #3498db; color: #fff; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Доступные переговорные комнаты</h1>
            <table>
                <thead>
                    <tr><th>ID</th><th>Название</th><th>Вместимость</th></tr>
                </thead>
                <tbody>
    """

    for row in rooms:
        html += f"<tr><td>{row[0]}</td><td>{row[1]}</td><td>{row[2]}</td></tr>"

    html += """
                </tbody>
            </table>
            
            <h2 style="text-align: center; margin-top: 30px;">Забронировать комнату</h2>
            <form action="/book" method="POST" style="display: flex; flex-direction: column; gap: 10px; max-width: 400px; margin: 0 auto;">
                <select name="room_id" required style="padding: 10px;">
                    <option value="" disabled selected>Выберите комнату</option>
                    <option value="1">Переговорная №1</option>
                    <option value="2">Переговорная №2</option>
                    <option value="3">Переговорная №3</option>
                    <option value="4">Переговорная №4</option>
                    <option value="5">Переговорная №5</option>
                </select>
                <input type="text" name="user_name" placeholder="Ваше имя" required style="padding: 10px;">
                <input type="datetime-local" name="start_time" required style="padding: 10px;">
                <button type="submit" style="padding: 10px; background-color: #3498db; color: white; border: none; border-radius: 5px; cursor: pointer;">Забронировать</button>
            </form>

            <h2 style="text-align: center; margin-top: 40px;">Текущие бронирования</h2>
            <table style="margin-top: 20px;">
                <thead>
                    <tr><th>ID</th><th>Комната</th><th>Кто забронировал</th><th>Время</th></tr>
                </thead>
                <tbody>
    """

    for b in bookings:
        html += f"<tr><td>{b[0]}</td><td>{b[1]}</td><td>{b[2]}</td><td>{b[3]}</td></tr>"

    html += """
                </tbody>
            </table>
        </div>
    </body>
    </html>
    """
    return html
     






if __name__ == '__main__':
      app.run(debug=True)
