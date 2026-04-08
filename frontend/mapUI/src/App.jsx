import Map from "./Components/Map";
import AirlineIcon from "./Components/AirlineIcon";
import * as mapService from "./services/map";
import { useState, useEffect, useRef } from "react";
import { clsx } from 'clsx';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faArchway } from '@fortawesome/free-solid-svg-icons';

const App = () => {
  const [maps, setMaps] = useState([]);
  const [currentFloor, setCurrentFloor] = useState(1);
  const [flashingAirline, setFlashingAirline] = useState(null);
  const lastSeenTimestamp = useRef(null);

  useEffect(() => {
    const fetchMaps = async () => {
      const response = await mapService.getMaps();
      const result = await response.json();
      setMaps(result);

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

  const filteredLots = maps
    .filter((lot) => lot.parking_floor_level == currentFloor)
    .sort((a, b) => a.lot_id - b.lot_id);
  const parkingLots = filteredLots.map((lot) => <Map lotInfo={lot} key={lot.lot_id} />);

  const handleCarLeave = async () => {
    const unavailableLots = maps.filter((lot) => !lot.is_available && lot.parking_floor_level === currentFloor);
    if (unavailableLots.length === 0) return;
    const randomLot = unavailableLots[Math.floor(Math.random() * unavailableLots.length)];
    await mapService.setLotAvailability(randomLot.lot_id, true);
  };

  const floorButtonClass = (floor) => clsx(
    "px-8 py-3 rounded-full text-sm tracking-[3px] uppercase transition-all duration-300",
    currentFloor === floor
      ? "bg-sky-500/40 border border-sky-400 text-sky-400"
      : "bg-white/10 border border-white/20 text-white/50 hover:border-white/40"
  );

  return (
    <div className="flex justify-center">
      <div className="py-10 flex flex-col items-center min-h-screen bg-slate-800/90 w-screen max-w-4xl">
        <h1 className="text-white text-4xl font-bold tracking-widest mb-8">
          PARKING MAP
        </h1>

        {/* 3x3 layout wrapper */}
        <div className="grid grid-cols-[220px_377px_220px] grid-rows-[120px_377px_120px] gap-4">

          {/* top empty */}
          <div />

          {/* top - Terminal C */}
          <div className="flex flex-col items-center justify-end gap-2 pb-2">
            <div className="flex gap-10">
              <AirlineIcon airline="Delta" label="Delta airline" flashingAirline={flashingAirline} />
              <AirlineIcon airline="JAL" label="JAL airline" flashingAirline={flashingAirline} />
            </div>
            <FontAwesomeIcon icon={faArchway} className="text-white/40 text-3xl" />
            <span className="text-sky-500 text-[11px] font-bold tracking-[3px] uppercase">Terminal C</span>
          </div>

          {/* top empty */}
          <div />

          {/* left - Terminal B */}
          <div className="flex items-center justify-center gap-3">
            <div className="flex flex-col gap-4">
              <AirlineIcon airline="Air Canada" label="Canada Airline" flashingAirline={flashingAirline} />
              <AirlineIcon airline="Lufthansa" label="Lufthansa Airline" flashingAirline={flashingAirline} />
            </div>
            <div className="flex flex-col items-center justify-center">
              <FontAwesomeIcon icon={faArchway} className="text-white/40 text-3xl" />
              <span className="text-sky-500 text-[11px] font-bold tracking-[3px] uppercase">Terminal B</span>
            </div>
          </div>

          {/* CENTER - the actual map */}
          <div className="flex flex-wrap border border-white/20 w-[377px] h-[377px]">
            {parkingLots}
          </div>

          {/* right - Terminal A */}
          <div className="flex items-center justify-center gap-3">
            <div className="flex flex-col items-center justify-center">
              <FontAwesomeIcon icon={faArchway} className="text-white/40 text-3xl" />
              <span className="text-sky-500 text-[11px] font-bold tracking-[3px] uppercase">Terminal A</span>
            </div>
            <div className="flex flex-col gap-4">
              <AirlineIcon airline="Korean Air" label="Korean Airline" flashingAirline={flashingAirline} />
              <AirlineIcon airline="United" label="United Airline" flashingAirline={flashingAirline} />
            </div>
          </div>

          {/* bottom empty */}
          <div />

          {/* bottom - Terminal D */}
          <div className="flex flex-col items-center justify-end gap-2 pb-2">
            <FontAwesomeIcon icon={faArchway} className="text-white/40 text-3xl" />
            <span className="text-sky-500 text-[11px] font-bold tracking-[3px] uppercase">Terminal D</span>
            <div className="flex gap-10">
              <AirlineIcon airline="Canadian North" label="Canadian North" flashingAirline={flashingAirline} />
              <AirlineIcon airline="Alaska Airlines" label="Alaska airline" flashingAirline={flashingAirline} />
            </div>
          </div>

          {/* bottom empty */}
          <div />

        </div>

        <div className="flex gap-4 mt-6">
          <button onClick={() => setCurrentFloor(1)} className={floorButtonClass(1)}>
            Floor 1
          </button>
          <button onClick={() => setCurrentFloor(2)} className={floorButtonClass(2)}>
            Floor 2
          </button>
        </div>

        <button
          onClick={handleCarLeave}
          className="mt-4 px-8 py-3 rounded-full text-sm tracking-[3px] uppercase transition-all duration-300 bg-white/10 border border-white/20 text-white/50 hover:border-emerald-400 hover:text-emerald-400"
        >
          CAR LEAVE
        </button>

      </div>
    </div>
  );
};

export default App;
