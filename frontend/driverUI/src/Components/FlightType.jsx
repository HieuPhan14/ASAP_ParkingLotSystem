import { Link } from 'react-router-dom';
import DeArrCard from './DeArrCard.jsx';
import Modal from './Modal.jsx';
import { useState } from 'react';
import PageBackground from './PageBackground';

const FlightType = () => {
    const [isPopUp, setPopUp] = useState(false);
    const [selectedfloor, setFloor] = useState(null);

    const handleFloorSelect = (floor) => {
        setPopUp(true);
        setFloor(floor);
    };

    return (
        <>
            <PageBackground>
                <div className="z-10 flex w-full justify-around items-center h-full">
                    <DeArrCard onSelect={handleFloorSelect} type="Departure" />
                    <DeArrCard onSelect={handleFloorSelect} type="Arrival" />
                </div>

                <Link to="/" className="z-10 absolute bottom-10 border border-white/35 rounded-lg px-8 py-3 text-white text-sm tracking-[3px] hover:border-amber-500 hover:text-amber-600 transition-all duration-500">
                    START OVER
                </Link>
            </PageBackground>

            {isPopUp && <Modal onClose={() => setPopUp(false)} floor={selectedfloor} />}
        </>
    );
};

export default FlightType;
