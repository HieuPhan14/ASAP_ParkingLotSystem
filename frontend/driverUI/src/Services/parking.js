
// export const sendFlightData = (floorNumber, airline) => 
//     fetch(
//       "http://127.0.0.1:8000/"
//       , 
//       {
//         method: "POST",
//         headers: {
//             "Content-Type": "application/json",
//         },
//         body: JSON.stringify({floorNumber, airline}),
//       }
//     ); 


  
export const sendFlightData = async (floorNumber, airline) => {
  const res = await fetch(
    "http://127.0.0.1:8000/assign_parking_spot"
    , 
    {
      method: "POST",
      headers: {
          "Content-Type": "application/json",
        },
      body: JSON.stringify({
        floor_level: floorNumber, 
        airline: airline}),
    }); 
    return res.json();
};