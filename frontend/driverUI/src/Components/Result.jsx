import { useLocation } from "react-router-dom";
import img from "../assets/airport_firstpage.jpg";
import {Link} from 'react-router-dom';

const Result = () => {
    const location = useLocation();
    const { result } = location.state || {};
    console.log(result)

    return <div className="flex justify-center">
        <div className="relative flex flex-col items-center bg-cover bg-center bg-no-repeat h-screen w-screen max-w-4xl"
            style={{backgroundImage: `url(${img})`}}
        >

        <div className="absolute inset-0 bg-black/40"></div>

        <div className="z-10 gap-6 mt-20 flex flex-col items-center justify-center">
            <h1 className="text-white mb-10 text-4xl font-black tracking-widest">
                YOUR ASSIGNED PARKING LOT 
            </h1>

            <div className="flex flex-col items-center bg-white/10 backdrop-blur-2xl border border-white/20 rounded-2xl px-16 py-10 shadow-2xl">
                <div className="flex flex-col items-center">
                    <span className="text-white/50 text-lg tracking-[4px]">LOT ID</span>
                    <span className="text-white text-5xl font-black">{result.assigned_parking_lot.id}</span>
                </div>
            </div>

            <div className="w-full h-[1px] bg-white/50">
                <div className="flex justify-center gap-12">
                    {/* <div className="flex flex-col items-center">
                        <span className="text-white/50 text-3xl tracking-[4px]">ZONE</span>
                        <span className="text-sky-400 text-4xl font-bold">{result.zone}</span>
                    </div> */}

                    <div className="flex flex-col items-center">
                        <span className="text-white/50 text-3xl tracking-[4px]">FLOOR</span>
                        <span className="text-sky-400 text-4xl font-bold">{result.assigned_parking_lot.floor_level}</span>
                    </div>
                </div>
            </div>

            <Link to="/" className="mt-80 border border-white/35 rounded-lg px-8 py-3 text-white text-sm tracking-[3px] hover:border-amber-500 hover:text-amber-600 transition-all duration-500">
                    START OVER
            </Link>
        </div>



        </div>
    </div>
};

export default Result;

