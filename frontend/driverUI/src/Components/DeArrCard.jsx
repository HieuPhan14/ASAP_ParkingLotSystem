import clsx from 'clsx';

const DeArrCard = (props) => {
    const {type, color, onTouch} = props;
    const floorMap = {
        Departure: 1,
        Arrival: 2,
    };

    const floor = floorMap[type];

    return <div>
        <button className={clsx("rounded-xl shadow-xl border border-black w-[300px] h-[400px]", color)}
            onClick={() => {
                onTouch(floor);
            }}       
        >
            {type}
        </button>
    </div>
};

export default DeArrCard;