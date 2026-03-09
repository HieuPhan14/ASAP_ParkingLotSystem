import {Link} from 'react-router-dom';
import DeArrCard from './DeArrCard.jsx'
import Modal from './Modal.jsx'
import {useState} from 'react'

const FlightType = () => {
    const [isPopUp, setPopUp] = useState(false);
    const [selectedfloor, setFloor] = useState(null);

    return <>
        <div className="flex justify-center bg-amber-50">
            <div className="flex flex-col items-center justify-center border border-red-500 h-screen w-screen max-w-4xl">
                <div className="flex w-full justify-around">
                    <DeArrCard onTouch = {(floor) => {
                        setPopUp(true);
                        setFloor(floor);
                    }} 
                    type="Departure" 
                    color="bg-indigo-100"/>

                    <DeArrCard onTouch = {(floor) => {
                        setPopUp(true);
                        setFloor(floor);
                    }} 
                    type="Arrival" 
                    color="bg-orange-100"/>
                </div>

                <Link to="/" className="border border-red-500 mt-50">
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