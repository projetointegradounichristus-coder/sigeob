import React, { useState } from 'react';

import Propriedade from './Propriedade'
import PropriedadeNovo from './PropriedadeNovo';
import Estado from './Estado';
import Contador from './Contador';


export default function App() {
  const [count, setCounter] = useState(0);
  const [count2, setCounter2] = useState(0);


 function increment2() {
    setCounter2(count2 + 2);
  }

  function increment() {
    setCounter(count + 1);
  }

  return (

    <div>
      <h1>Ola mundo</h1>
      <Propriedade title="Conceito de Propriedade"></Propriedade>
      <PropriedadeNovo>Conceito de Propriedade 2</PropriedadeNovo>
      <Estado>
        Counter: {count}
      </Estado>
      <button onClick={increment}>Add</button>

      <Contador>
        Contador: {count2}
      </Contador>
      <button onClick={increment2}>Adicionar</button>
    </div>
  );
}