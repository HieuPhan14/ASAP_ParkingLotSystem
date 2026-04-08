import { clsx } from 'clsx';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faPlaneDeparture } from '@fortawesome/free-solid-svg-icons';

const AirlineIcon = ({ airline, label, flashingAirline }) => (
    <div className="flex flex-col items-center gap-2">
        <FontAwesomeIcon
            icon={faPlaneDeparture}
            className={clsx("text-xl", flashingAirline === airline ? "text-amber-400 animate-pulse" : "text-sky-600")}
        />
        <span className="text-white/50 text-[9px] tracking-widest uppercase">{label}</span>
    </div>
);

export default AirlineIcon;
