import img from "../assets/airport_firstpage.jpg";

const PageBackground = ({ children }) => {
    return (
        <div className="flex justify-center">
            <div
                className="relative flex flex-col items-center bg-cover bg-center bg-no-repeat h-screen w-screen max-w-4xl"
                style={{ backgroundImage: `url(${img})` }}
            >
                <div className="absolute inset-0 bg-black/40"></div>
                {children}
            </div>
        </div>
    );
};

export default PageBackground;
