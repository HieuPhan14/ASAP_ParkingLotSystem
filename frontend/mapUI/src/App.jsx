import Map from "./Components/Map"
import * as mapService from "./services/map"
import { useState, useEffect } from "react"

const App = () => {
  const [maps, setMaps] = useState([]);
  
  useEffect (() => {
    const fetchMaps = async () => {
      const response = await mapService.getMaps();
      const result = await response.json();
      console.log(result);
      setMaps(result);
    };
    fetchMaps();

    const interval = setInterval(fetchMaps, 1000);
    return () => clearInterval(interval);
  }, []);

  const parkingLots = maps.map((lot) => <Map lotInfo={lot} key={lot.lot_id}/>)

  return (   
    <div className="flex justify-center">
      <div className="py-10 flex flex-col items-center min-h-screen bg-slate-800/90 w-screen max-w-4xl">
        <h1 className="text-white text-4xl font-bold tracking-widest mb-8">
          PARKING MAP
        </h1>
        
        <div className="border border-red-400 flex flex-wrap border border-white/20 w-[377px]">
          {parkingLots}
        </div>
{/* 
        <div className="mt-4 text-white/50 text-xs tracking-[4px]">
          {maps.length > 0 && `FLOOR LEVEL ${maps[0].parking_floor_level}`}
        </div> */}
      </div>
    </div>
  )
}

export default App;
