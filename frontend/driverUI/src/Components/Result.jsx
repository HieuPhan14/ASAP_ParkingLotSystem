import { useLocation } from "react-router-dom";

const Result = () => {
    const location = useLocation();
    const { result } = location.state || {};

    return <div className="flex flex-col justify-center items-center">
        <div>your assigned parking lot is: </div>
        <div>lot_id: {result.lot_id}</div>
        <div>zone: {result.zone}</div>
    </div>
};

export default Result;

