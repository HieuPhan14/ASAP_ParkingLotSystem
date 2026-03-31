import { BrowserRouter, Routes, Route} from 'react-router-dom';
import Begin from './Components/Begin'
import FlightType from './Components/FlightType'
import Result from './Components/Result'

const App = () => {
  return (
   <BrowserRouter>
      <Routes>
        <Route path="/" element={<Begin />}/>
        <Route path="/flight_type" element={<FlightType />}/>
        <Route path="/result" element={<Result />}/>
      </Routes>
   </BrowserRouter>
  );
};

export default App;
