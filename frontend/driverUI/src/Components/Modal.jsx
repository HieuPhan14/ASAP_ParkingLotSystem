import * as parkingService from "../Services/parking";
import {useState} from 'react';
import { useNavigate } from "react-router-dom";

const Modal = (props) => {
    const [airline, setAirline] = useState("korean");
    const navigate = useNavigate();

    const { floor } = props;

    return <div>
        <div className="flex justify-center items-center bg-neutral-800/80 backdrop-blur-sm  rounded-lg fixed top-0 w-full h-full">
            <form className="flex flex-col justify-around bg-amber-100 items-center w-96 h-96 rounded-lg shadow-xl"
                // onSubmit = {async(e) => {
                //     e.preventDefault();
                //     await parkingService.sendFlightData(floor, airline);
                //     onClose();
                // }
                onSubmit = {async(e) => {
                    e.preventDefault();
                    const result = await parkingService.sendFlightData(floor, airline);
                    console.log(result);
                    navigate("/result", {state: {result}});
                }
                }
            >
                <div className="flex flex-col">
                    <label htmlFor="flightType">Pick the flight you go</label>
                    <select
                        id = "flightType"
                        className="bg-slate-100 mt-3"
                        value={airline}
                        onChange = {(e) => setAirline(e.target.value)}
                    >
                        <option value="korean">Korean</option>
                        <option value="iran">Iran</option>
                        <option value="vietnam">Vietnam</option>
                    </select>
                </div>
                    <button
                    className="border border-black p-2 bg-amber-500"
                    type="submit"
                    >Submit</button>

            </form>

        </div>
    </div>
};

export default Modal;