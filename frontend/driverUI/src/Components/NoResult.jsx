import { Link } from 'react-router-dom';
import PageBackground from './PageBackground';

const NoResult = () => {
    return (
        <PageBackground>
            <div className="z-10 gap-6 mt-20 flex flex-col items-center justify-center">
                <h1 className="text-white mb-10 text-4xl font-black tracking-widest">
                    NO PARKING AVAILABLE
                </h1>

                <div className="flex flex-col items-center bg-white/10 backdrop-blur-2xl border border-white/20 rounded-2xl px-16 py-10 shadow-2xl">
                    <span className="text-white/50 text-lg tracking-[4px] mb-4">STATUS</span>
                    <span className="text-red-400 text-2xl font-bold tracking-widest text-center">
                        No parking spots are available at this time
                    </span>
                    <span className="text-white/40 text-sm tracking-widest mt-4 text-center">
                        Please try again later or contact staff for assistance
                    </span>
                </div>

                <Link
                    to="/"
                    className="mt-50 border border-white/35 rounded-lg px-8 py-3 text-white text-sm tracking-[3px] hover:border-amber-500 hover:text-amber-600 transition-all duration-500"
                >
                    START OVER
                </Link>
            </div>
        </PageBackground>
    );
};

export default NoResult;
