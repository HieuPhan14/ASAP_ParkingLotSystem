import { Link } from 'react-router-dom';
import PageBackground from './PageBackground';

const Begin = () => {
    return (
        <PageBackground>
            <Link to="/flight_type" className="z-10 flex flex-col items-center justify-center h-full w-full">
                <h1 className="text-6xl font-black text-white tracking-widest">
                    WELCOME
                </h1>

                <p className="text-sky-300 text-base tracking-[8px]">
                    ASAP PARKING SYSTEM
                </p>

                <div className="mt-80 border border-white/30 rounded-full px-10 py-4 text-white text-lg tracking-[4px]">
                    TOUCH ANYWHERE TO BEGIN
                </div>
            </Link>
        </PageBackground>
    );
};

export default Begin;
