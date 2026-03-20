import * as parkingService from "../Services/parking";
import {useState} from 'react';
import { useNavigate } from "react-router-dom";

const Modal = (props) => {
    const [airline, setAirline] = useState("korean");
    const navigate = useNavigate();

    const { floor } = props;

    return <div>
        <div className="z-20 flex justify-center items-center bg-black/60 backdrop-blur-sm fixed top-0 w-full h-full">
            <form className="flex flex-col justify-around bg-white/10 backdrop-blur-2xl items-center w-96 h-96 rounded-2xl shadow-2xl border border-white/20"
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
                    <label htmlFor="flightType"
                        className="text-white text-sm tracking-[3px] mb-2"
                    >
                        CHOOSE YOUR AIRLINE</label>
                    <select
                        id = "flightType"
                        className="bg-white/10 border border-white/20 text-white rounded-lg px-4 py-2 mt-3 tracking-widest cursor-pointer"
                        value={airline}
                        onChange = {(e) => setAirline(e.target.value)}
                    >
<<<<<<< Updated upstream
                        <option className="bg-slate-800 text-white" value="korean">Korean</option>
                        <option className="bg-slate-800 text-white" value="iran">Iran</option>
                        <option className="bg-slate-800 text-white" value="vietnam">Vietnam</option>
=======
                        <option className="bg-slate-800 text-white" value="Korean Air">Korean Airline</option>
                        <option className="bg-slate-800 text-white" value="United">United Airline</option>
                        <option className="bg-slate-800 text-white" value="Air Canada">Canada Airline</option>
                        <option className="bg-slate-800 text-white" value="Lufthansa">Lufthansa Airline</option>
                        <option className="bg-slate-800 text-white" value="Delta">Delta Airline</option>
                        <option className="bg-slate-800 text-white" value="JAL">JAL Airline</option>
                        <option className="bg-slate-800 text-white" value="Canadian North">Canadian North Airline</option>
                        <option className="bg-slate-800 text-white" value="Alaska Airlines">Alaska Airlines</option>
>>>>>>> Stashed changes
                    </select>
                </div>
                    <button
                    className="border border-white/30 rounded-full px-10 py-3 text-white tracking-[4px] text-sm bg-white/10 hover:bg-white/20 hover:border-sky-400 transition-all duration-500"
                    type="submit"
                    >SUBMIT</button>

            </form>

        </div>
    </div>
};

export default Modal;