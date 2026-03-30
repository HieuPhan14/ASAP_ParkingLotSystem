import * as parkingService from "../Services/parking";
import {useState} from 'react';
import { useNavigate } from "react-router-dom";

const Modal = (props) => {
    const [airline, setAirline] = useState("Alaska Airlines");
    const navigate = useNavigate();

    const { floor } = props;

    const airlines = [
        {value: "Korean Air", label: "Korean Airline" },
        {value: "United", label: "United Airline" },
        {value: "Air Canada", label: "Canada Airline" },
        {value: "Lufthansa", label: "Lufthansa Airline" },
        {value: "Delta", label: "Delta Airline" },
        {value: "JAL", label: "JAL Airline" },
        {value: "Canadian North", label: "Canadian North Airline" },
        {value: "Alaska Airlines", label: "Alaska Airlines" },
    ].sort((a,b) => a.label.localeCompare(b.label));

    return <div>
        <div className="z-20 flex justify-center items-center bg-black/60 backdrop-blur-sm fixed top-0 w-full h-full">
            <form className="flex flex-col justify-around bg-white/10 backdrop-blur-2xl items-center w-96 h-96 rounded-2xl shadow-2xl border border-white/20"
                onSubmit = {async(e) => {
                    e.preventDefault();
                    const result = await parkingService.sendFlightData(floor, airline);
                    console.log(result);
                    if (result.success) {
                        navigate("/result", {state: {result}});
                    } else {
                        navigate("/no_result");
                    }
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
                        {airlines.map((a) => (
                            <option 
                                key = {a.value}
                                className="bg-slate-800 text-white" value= {a.value}
                            >{a.label}</option>
                        ))}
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