import { useLocation } from "react-router-dom";
import { Link } from 'react-router-dom';
import PageBackground from './PageBackground';

const Result = () => {
    const location = useLocation();
    const { result } = location.state || {};

    return (
        <PageBackground>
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
        </PageBackground>
    );
};

export default Result;
