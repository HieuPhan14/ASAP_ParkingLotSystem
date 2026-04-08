import { BrowserRouter, Routes, Route} from 'react-router-dom';
import Begin from './Components/Begin'
import FlightType from './Components/FlightType'
import Result from './Components/Result'
import NoResult from './Components/NoResult'

const App = () => {
  return (
   <BrowserRouter>
      <Routes>
        <Route path="/" element={<Begin />}/>
        <Route path="/flight_type" element={<FlightType />}/>
        <Route path="/result" element={<Result />}/>
        <Route path="/no_result" element={<NoResult />}/>
      </Routes>
   </BrowserRouter>
  );
};

export default App;
