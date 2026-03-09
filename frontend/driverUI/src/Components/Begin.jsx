import {Link} from 'react-router-dom';
import img from "../assets/airport_firstpage.jpg";

const Begin = () => {
    return <div className="flex justify-center">
    
    <Link to="/flight_type">
            <div className="relative flex flex-col items-center bg-cover bg-center bg-no-repeat h-screen w-screen max-w-4xl"
               style={{backgroundImage: `url(${img})`}}
            >
                {/*background absolute to relative parent*/}
                <div className="absolute inset-0 bg-black/40"></div>
                
                {/*text section*/}
                <div className="z-10 flex flex-col items-center justify-center h-full"> 
                    <h1 className="text-6xl font-black text-white tracking-widest">
                        WELCOME
                    </h1>

                    <p className="text-sky-300 text-base tracking-[8px]">
                        ASAP PARKING SYSTEM
                    </p>

                    <div className="mt-80 border border-white/30 rounded-full px-10 py-4 text-white text-lg tracking-[4px]">
                        TOUCH ANYWHERE TO BEGIN
                    </div>
                </div>
            </div>
    </Link>

    </div> 
};

export default Begin;