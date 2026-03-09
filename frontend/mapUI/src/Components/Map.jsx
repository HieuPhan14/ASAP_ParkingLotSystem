import { clsx } from 'clsx';

const Map = (props) => {
    const {lotInfo} = props;
    
    return (
    <div className={clsx(
        lotInfo.is_available ? "bg-emerald-500/50 hover:bg-emerald-500/80" : "bg-red-500/40 hover:bg-red-500/80", 
        "w-[75px] h-[75px] border border-white/10 flex flex-col items-center justify-center gap-1 cursor-default transition-all duration-300"
    )}>   

    <span className='text-white/60 text-base tracking-widest'> 
        {lotInfo.lot_id}
    </span>

    <span className={clsx(
        lotInfo.is_available ? "text-emerald-400" : "text-red-400", 
        "text-xs font-bold"
    )}>
        {lotInfo.is_available ? "FREE" : "OCCUPIED"}
    </span>
    </div>        
    )
    
    
};

export default Map;