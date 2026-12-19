"use client";

import {useState} from 'react';
import {ClipboardCheck, RotateCcw} from 'lucide-react';
import ScoreBenchmark from './ScoreBenchmark';
import styles from './audit-preparation.module.css';

const preparation = [
  {title:'Explain the project', detail:'Write a README with its purpose and setup instructions.'},
  {title:'Record dependencies', detail:'Include version constraints and a lockfile where supported.'},
  {title:'Document how to run it', detail:'List configuration, launch commands and expected output.'},
  {title:'Clarify data requirements', detail:'Describe data sources and preparation if the project needs them.'},
  {title:'Make verification repeatable', detail:'Include test commands and describe a successful result.'},
  {title:'Document ownership and changes', detail:'Add license, attribution and version history information.'},
];

export default function AuditPreparation() {
  const [checked,setChecked] = useState<string[]>([]);
  const [exampleScore,setExampleScore] = useState(72);

  function update(title:string, complete:boolean) {
    setChecked(current => complete ? [...current,title] : current.filter(item => item !== title));
  }

  return <section className={styles.grid} aria-label="Prepare for your audit">
    <section className={styles.checklist} aria-labelledby="preparation-title">
      <header className={styles.header}>
        <div>
          <h2 id="preparation-title"><ClipboardCheck size={21} aria-hidden="true"/>Pre-audit checklist</h2>
          <p>Mark the items you have ready for someone else to reproduce your project.</p>
        </div>
        <button type="button" onClick={()=>setChecked([])} disabled={!checked.length} aria-label="Reset preparation checklist">
          <RotateCcw size={16} aria-hidden="true"/>
        </button>
      </header>
      <div className={styles.progress}>
        <span aria-live="polite"><strong>{checked.length} / {preparation.length}</strong> ready</span>
        <progress value={checked.length} max={preparation.length} aria-label="Preparation checklist progress"/>
      </div>
      <ul className={styles.items}>
        {preparation.map(item => <li key={item.title}>
          <label>
            <input type="checkbox" checked={checked.includes(item.title)} onChange={e=>update(item.title,e.target.checked)}/>
            <span><strong>{item.title}</strong><small>{item.detail}</small></span>
          </label>
        </li>)}
      </ul>
    </section>
    <ScoreBenchmark score={exampleScore} coverage={100} possible_max={exampleScore} provisional={false}
      onExampleScoreChange={setExampleScore}/>
  </section>;
}
