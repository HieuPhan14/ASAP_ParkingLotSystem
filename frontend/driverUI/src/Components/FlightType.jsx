import {Link} from 'react-router-dom';
import DeArrCard from './DeArrCard.jsx'
import Modal from './Modal.jsx'
import {useState} from 'react'
import img from "../assets/airport_firstpage.jpg";

const FlightType = () => {
    const [isPopUp, setPopUp] = useState(false);
    const [selectedfloor, setFloor] = useState(null);

    return <>
        <div className="flex justify-center">
            <div className="relative flex flex-col items-center justify-center h-screen w-screen max-w-4xl bg-cover bg-center bg-no-repeat"
                style={{backgroundImage: `url(${img})`}}
            >
                <div className="absolute inset-0 bg-black/40 pointer-events-none"></div>

                <div className="z-10 flex w-full justify-around">
                    <DeArrCard onTouch = {(floor) => {
                        setPopUp(true);
                        setFloor(floor);
                    }} 
                    type="Departure" 
                    />

                    <DeArrCard onTouch = {(floor) => {
                        setPopUp(true);
                        setFloor(floor);
                    }} 
                    type="Arrival" 
                    />
                </div>

                <Link to="/" className="mt-30 border border-white/35 rounded-lg px-8 py-3 text-white text-sm tracking-[3px] hover:border-amber-500 hover:text-amber-600 transition-all duration-500">
                    START OVER
                </Link>
            </div>
        </div>
        { 
            isPopUp && <Modal onClose={() => setPopUp(false)} floor={selectedfloor}/>
        }
      
    </>;
};

export default FlightType;