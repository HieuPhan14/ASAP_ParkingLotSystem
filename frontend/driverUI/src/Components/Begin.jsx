import {Link} from 'react-router-dom';
import img from "../assets/parking.jpg";

const Begin = () => {
    return <div className="flex justify-center">
    
    <Link to="/flight_type">
        <div className="flex">
            <div className="flex flex-col items-center border border-black bg-amber-50 h-screen w-screen max-w-4xl">
                <img src={img} className="mt-20 w-[400px] h-[400px] object-cover" />
                <div className="mt-20 text-4xl font-bold text-amber-900/70"> 
                    Touch anywhere to begin
                </div>
            </div>
        </div>
    </Link>

    </div> 
};

export default Begin;