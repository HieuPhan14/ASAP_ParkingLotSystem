
const DeArrCard = (props) => {
    const {type, onTouch} = props;
    const floorMap = {
        Departure: 1,
        Arrival: 2,
    };

    const floor = floorMap[type];

    return <div>
        <button className={"rounded-2xl border border-white/20 w-[300px] h-[400px] bg-white/2 backdrop-blur-2xl text-white text-2xl font-bold tracking-widest uppercase shadow-[0_0_50px_rgba(116,212,255,0.1)] hover:border-sky-400/60 hover:shadow-[0_0_50px_rgba(116,212,255,0.3)] transition-all duration-300"}
            onClick={() => {
                onTouch(floor);
            }}       
        >
            {type}
        </button>
    </div>
};

export default DeArrCard;