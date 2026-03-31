export const getMaps = () =>
    fetch(
      "http://127.0.0.1:8000/get_all_parking_lots_db"
    );

export const getLastAssigned = () =>
    fetch(
      "http://127.0.0.1:8000/last_assigned"
    );

export const setLotAvailability = (lotId, isAvailable) =>
    fetch(
      `http://127.0.0.1:8000/parking_lots/${lotId}/${isAvailable}/availability`, {
        method: "PATCH",
      });