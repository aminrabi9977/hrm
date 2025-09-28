import React, { useState } from 'react';  

const MyComponent = () => {  
    const [imageSrc, setImageSrc] = useState('http://localhost:8503/logo?theme=light');  

    const changeImage = () => {  
        setImageSrc('C:/Users/rabieii.amin/Desktop/ful/chainlit//public/ef.png'); // آدرس تصویر جدید را اینجا قرار دهید  
    };  

    return (  
        <div className="MuiStack-root css-14k6mw7">  
            <img src={imageSrc} alt="logo" style={{ maxHeight: '25px' }} />  
            <button onClick={changeImage}>تغییر تصویر</button>  
        </div>  
    );  
};  

export default MyComponent;

<MyComponent />