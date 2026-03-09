export const getMaps = () =>
    fetch(
      "http://127.0.0.1:8000/get_all_parking_lots_db"
    );