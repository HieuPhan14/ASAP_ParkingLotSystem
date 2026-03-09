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

    // const interval = setInterval(fetchMaps, 1000);
    // return () => clearInterval(interval);
  }, []);

  const parkingLots = maps.map((lot) => <Map lotInfo={lot} key={lot.lot_id}/>)

  return (   
    <div className="flex justify-center">
      <div className="flex flex-wrap border border-neutral-500 w-[377px] h-[377px]">
        {parkingLots}
      </div>
    </div>
  )
}

export default App
