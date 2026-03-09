import { clsx } from 'clsx';

const Map = (props) => {
    const {lotInfo} = props;
    
    return (
    <div className={clsx(lotInfo.is_available ? "bg-green-200" : "bg-red-400", "w-[75px] h-[75px] border border-neutral-500 ")}    
    >   
     {lotInfo.lot_id}
    </div>        
    )
    
    
};

export default Map;