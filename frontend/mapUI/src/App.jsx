import Map from "./Components/Map"
import * as mapService from "./services/map"
import { useState, useEffect } from "react"
import {clsx} from 'clsx'

const App = () => {
  const [maps, setMaps] = useState([]);
  const [currentFloor, setCurrentFloor] = useState(1);
  
  useEffect (() => {
    const fetchMaps = async () => {
      const response = await mapService.getMaps();
      const result = await response.json();
      console.log(result);
      setMaps(result);
    };
    fetchMaps();

    // const interval = setInterval(fetchMaps, 1000);
    // return () => clearInterval(interval);
  }, []);

  const filteredLots = maps.filter((lot) => lot.parking_floor_level == currentFloor)
  const parkingLots = filteredLots.map((lot) => <Map lotInfo={lot} key={lot.lot_id}/>)

  return (   
<<<<<<< Updated upstream
    <div className="flex flex-col items-center justify-center min-h-screen bg-slate-800/90">
      <h1 className="text-white text-4xl font-bold tracking-widest mb-8">
        PARKING MAP
      </h1>
      
      <div className="flex flex-wrap border border-white/20 w-[377px] h-[377px]">
        {parkingLots}
      </div>

      <div className="mt-4 text-white/50 text-xs tracking-[4px]">
        {maps.length > 0 && `FLOOR LEVEL ${maps[0].parking_floor_level}`}
=======
    <div className="flex justify-center">
      <div className="py-10 flex flex-col items-center min-h-screen bg-slate-800/90 w-screen max-w-4xl">
        <h1 className="text-white text-4xl font-bold tracking-widest mb-8">
          PARKING MAP
        </h1>
        
        <div className="border border-red-400 flex flex-wrap border border-white/20 w-[377px]">
          {parkingLots}
        </div>
        
      <div className= "flex gap-4 mt-6">
        <button
          onClick={() => setCurrentFloor(1)}
          className={clsx(
            "px-8 py-3 rounded-full text-sm tracking-[3px] uppercase transition-all duration-300",
            currentFloor === 1 
              ? "bg-sky-500/40 border border-sky-400 text-sky-400" 
              : "bg-white/10 border border-white/20 text-white/50 hover:border-white/40"
          )}
        >
          Floor 1
        </button>

        <button 
          onClick={() => setCurrentFloor(2)}
          className={clsx(
            "px-8 py-3 rounded-full text-sm tracking-[3px] uppercase transition-all duration-300",
            currentFloor === 2 
              ? "bg-sky-500/40 border border-sky-400 text-sky-400" 
              : "bg-white/10 border border-white/20 text-white/50 hover:border-white/40"
          )}
        >
          Floor 2
        </button>
>>>>>>> Stashed changes
      </div>
      </div>

    </div>
    
  )
}

export default App;
