import Map from "./Components/Map"
import * as mapService from "./services/map"
import { useState, useEffect, useRef } from "react"
import {clsx} from 'clsx'
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import { faPlaneDeparture } from '@fortawesome/free-solid-svg-icons'
import { faArchway } from '@fortawesome/free-solid-svg-icons'

const App = () => {
  const [maps, setMaps] = useState([]);
  const [currentFloor, setCurrentFloor] = useState(1);
  const [flashingAirline, setFlashingAirline] = useState(null);
  const lastSeenTimestamp = useRef(null);
  
  useEffect (() => {
    const fetchMaps = async () => {
      const response = await mapService.getMaps();
      const result = await response.json();
      console.log(result);
      setMaps(result);

      // flashing effect when airline assigned
      const response2 = await mapService.getLastAssigned();
      const { airline, assigned_at } = await response2.json();
      if (airline && assigned_at !== lastSeenTimestamp.current) {
        lastSeenTimestamp.current = assigned_at;
        setFlashingAirline(airline);
        setTimeout(() => setFlashingAirline(null), 3000);
      }
    };
    
    fetchMaps();

    const interval = setInterval(fetchMaps, 1000);
    return () => clearInterval(interval);
  }, []);

  const filteredLots = maps.filter((lot) => lot.parking_floor_level == currentFloor)
  const parkingLots = filteredLots.map((lot) => <Map lotInfo={lot} key={lot.lot_id}/>)

  // function randomly choose a spot to set available again
  const handleCarLeave = async () => {
    const unavailableLots = maps.filter((lot) => !lot.is_available && lot.parking_floor_level == currentFloor);
    if (unavailableLots.length == 0) return;
    const randomLot = unavailableLots[Math.floor(Math.random() * unavailableLots.length)];
    await mapService.setLotAvailability(randomLot.lot_id, true);
  }

  return (   
    <div className="flex justify-center">
      <div className="py-10 flex flex-col items-center min-h-screen bg-slate-800/90 w-screen max-w-4xl">
        <h1 className="text-white text-4xl font-bold tracking-widest mb-8">
          PARKING MAP
        </h1>
        
        {/* 3x3 layout wrapper */}
      <div className="grid grid-cols-[220px_377px_220px] grid-rows-[120px_377px_120px] gap-4">
        
        {/* top empty */}
        <div/>
        
        {/* top - Gate C */}
        <div className="flex flex-col items-center justify-end gap-2 pb-2">
          
          {/* airlines */}
          <div className="flex gap-10">
            <div className="flex flex-col items-center gap-2">
              <FontAwesomeIcon icon={faPlaneDeparture} className={clsx("text-xl", flashingAirline === "Delta" ? "text-amber-400 animate-pulse" : "text-sky-600")}/>
              <span className="text-white/50 text-[9px] tracking-widest uppercase">Delta airline</span>
            </div>
            <div className="flex flex-col items-center gap-2">
              <FontAwesomeIcon icon={faPlaneDeparture} className={clsx("text-xl", flashingAirline === "JAL" ? "text-amber-400 animate-pulse" : "text-sky-600")}/>
              <span className="text-white/50 text-[9px] tracking-widest uppercase">JAL airline</span>
            </div>
          </div>

          <FontAwesomeIcon icon={faArchway} className="text-white/40 text-3xl"/>
          <span className="text-sky-500 text-[11px] font-bold tracking-[3px] uppercase">Terminal C</span>
        </div>

        {/* top empty */}
        <div/>

        {/* left - Gate B */}
        <div className="flex items-center justify-center gap-3">
          <div className="flex flex-col gap-4">
            <div className="flex flex-col items-center gap-2">
              <FontAwesomeIcon icon={faPlaneDeparture} className={clsx("text-xl", flashingAirline === "Air Canada" ? "text-amber-400 animate-pulse" : "text-sky-600")}/>
              <span className="text-white/50 text-[9px] tracking-widest uppercase">Canada Airline</span>
            </div>
            <div className="flex flex-col items-center gap-2">
              <FontAwesomeIcon icon={faPlaneDeparture} className={clsx("text-xl", flashingAirline === "Lufthansa" ? "text-amber-400 animate-pulse" : "text-sky-600")}/>
              <span className="text-white/50 text-[9px] tracking-widest uppercase">Lufthansa Airline</span>
            </div>
          </div>

          <div className="flex flex-col items-center justify-center">
            <FontAwesomeIcon icon={faArchway} className="text-white/40 text-3xl"/>
            <span className="text-sky-500 text-[11px] font-bold tracking-[3px] uppercase">Terminal B</span>
          </div>
        </div>

        {/* CENTER - the actual map */}
        <div className="flex flex-wrap border border-white/20 w-[377px] h-[377px]">
          {parkingLots}
        </div>

        {/* right - Gate A */}
        <div className="flex items-center justify-center gap-3">
          <div className="flex flex-col items-center justify-center">
            <FontAwesomeIcon icon={faArchway} className="text-white/40 text-3xl"/>
            <span className="text-sky-500 text-[11px] font-bold tracking-[3px] uppercase">Terminal A</span>
          </div>

          <div className="flex flex-col gap-4">
            <div className="flex flex-col items-center gap-2">
              <FontAwesomeIcon icon={faPlaneDeparture} className={clsx("text-xl", flashingAirline === "Korean Air" ? "text-amber-400 animate-pulse" : "text-sky-600")}/>
              <span className="text-white/50 text-[9px] tracking-widest uppercase">Korean Airline</span>
            </div>
            <div className="flex flex-col items-center gap-2">
              <FontAwesomeIcon icon={faPlaneDeparture} className={clsx("text-xl", flashingAirline === "United" ? "text-amber-400 animate-pulse" : "text-sky-600")}/>
              <span className="text-white/50 text-[9px] tracking-widest uppercase">United Airline</span>
            </div>
          </div>

        </div>

        {/* bottom empty */}
        <div/>

        {/* bottom - Gate D */}
        <div className="flex flex-col items-center justify-end gap-2 pb-2">
          
          {/* airlines */}
          <FontAwesomeIcon icon={faArchway} className="text-white/40 text-3xl"/>
          <span className="text-sky-500 text-[11px] font-bold tracking-[3px] uppercase">Terminal D</span>

          <div className="flex gap-10">
            <div className="flex flex-col items-center gap-2">
              <FontAwesomeIcon icon={faPlaneDeparture} className={clsx("text-xl", flashingAirline === "Canadian North" ? "text-amber-400 animate-pulse" : "text-sky-600")}/>
              <span className="text-white/50 text-[9px] tracking-widest uppercase">Canadian North</span>
            </div>
            <div className="flex flex-col items-center gap-2">
              <FontAwesomeIcon icon={faPlaneDeparture} className={clsx("text-xl", flashingAirline === "Alaska Airlines" ? "text-amber-400 animate-pulse" : "text-sky-600")}/>
              <span className="text-white/50 text-[9px] tracking-widest uppercase">Alaska airline</span>
            </div>
          </div>

        </div>
        {/* bottom empty */}
        <div/>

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
      </div>

      <button
        onClick={handleCarLeave}
        className="mt-4 px-8 py-3 rounded-full text-sm tracking-[3px] uppercase transition-all duration-300
          bg-white/10 border border-white/20 text-white/50 hover:border-emerald-400 hover:text-emerald-400"
      >
        CAR LEAVE
      </button>

      </div>

    </div>
   
  )
}

export default App;
