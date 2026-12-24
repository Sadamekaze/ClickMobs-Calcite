"""Compare the port with the original Java MobListParser on controlled Bukkit doubles.

This does not test either game server or certify Bukkit/Calcite entity equivalence.
Generated files are confined to tests/generated.
"""
import json
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parent
source = root.parents[2] / 'Java/ClickMobs/paper/src/main/java'
generated = root / 'generated'
generated.mkdir(parents=True, exist_ok=True)

stubs = {
 'org/bukkit/entity/LivingEntity.java': '''package org.bukkit.entity; public interface LivingEntity { String kind(); String getCustomName(); boolean isSilent(); boolean isLeashed(); org.bukkit.persistence.PersistentDataContainer getPersistentDataContainer(); }''',
 'org/bukkit/entity/Ageable.java': 'package org.bukkit.entity; public interface Ageable extends LivingEntity { boolean isAdult(); }',
 'org/bukkit/entity/Tameable.java': 'package org.bukkit.entity; public interface Tameable extends LivingEntity { boolean isTamed(); }',
 'org/bukkit/entity/Monster.java': 'package org.bukkit.entity; public interface Monster extends LivingEntity {}',
 'org/bukkit/NamespacedKey.java': 'package org.bukkit; public record NamespacedKey(String value) { public static NamespacedKey fromString(String s) { return new NamespacedKey(s.contains(":") ? s : "minecraft:"+s); } }',
 'org/bukkit/persistence/PersistentDataContainer.java': '''package org.bukkit.persistence; public interface PersistentDataContainer { java.util.Set<org.bukkit.NamespacedKey> getKeys(); <P,C> C get(org.bukkit.NamespacedKey k, PersistentDataType<P,C> t); }''',
 'org/bukkit/persistence/PersistentDataType.java': '''package org.bukkit.persistence; public class PersistentDataType<P,C> {
 public static final PersistentDataType<String,String> STRING=new PersistentDataType<>();
 public static final PersistentDataType<Integer,Integer> INTEGER=new PersistentDataType<>();
 public static final PersistentDataType<Long,Long> LONG=new PersistentDataType<>();
 public static final PersistentDataType<Double,Double> DOUBLE=new PersistentDataType<>();
 public static final PersistentDataType<Boolean,Boolean> BOOLEAN=new PersistentDataType<>();
 public static final PersistentDataType<Byte,Byte> BYTE=new PersistentDataType<>();
 public static final PersistentDataType<Float,Float> FLOAT=new PersistentDataType<>();
 public static final PersistentDataType<Short,Short> SHORT=new PersistentDataType<>(); }''',
 'de/clickism/clickmobs/ClickMobs.java': 'package de.clickism.clickmobs; public class ClickMobs { public static final java.util.logging.Logger LOGGER=java.util.logging.Logger.getLogger("oracle"); }',
 'de/clickism/clickmobs/util/Utils.java': 'package de.clickism.clickmobs.util; public class Utils { public static String getKeyOfEntity(org.bukkit.entity.LivingEntity e) { return e.kind(); } }',
 'Oracle.java': '''import de.clickism.clickmobs.predicate.*; import org.bukkit.entity.*;
public class Oracle {
 record Animal(String kind, boolean baby, boolean tame, String name, boolean silent, boolean leash) implements Ageable,Tameable {
 public boolean isAdult(){return !baby;} public boolean isTamed(){return tame;} public String getCustomName(){return name;}
 public boolean isSilent(){return silent;} public boolean isLeashed(){return leash;}
 public org.bukkit.persistence.PersistentDataContainer getPersistentDataContainer(){throw new UnsupportedOperationException();}}
 record Enemy(String kind) implements Monster {
 public String getCustomName(){return null;} public boolean isSilent(){return false;} public boolean isLeashed(){return false;}
 public org.bukkit.persistence.PersistentDataContainer getPersistentDataContainer(){throw new UnsupportedOperationException();}}
 public static void main(String[] args) throws Exception {
 var parser=new MobListParser();
 for(String line: java.nio.file.Files.readAllLines(java.nio.file.Path.of(args[0]))) {
 var p=line.split("\\t",-1); LivingEntity entity=p[1].equals("zombie") ? new Enemy(p[1]) : new Animal(p[1],Boolean.parseBoolean(p[2]),Boolean.parseBoolean(p[3]),p[4].equals("NULL")?null:p[4],Boolean.parseBoolean(p[5]),Boolean.parseBoolean(p[6]));
 System.out.println(parser.parseMobList(java.util.List.of(p[0])).contains(entity));
 }}}
'''
}
for name, content in stubs.items():
    path = generated / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')

rules = ['cow', 'COW', '?all', '?hostile', 'not ?hostile', '?baby', '?tamed', '?silent', '?leashed', '?nametagged', '?nametagged(Friendly!)', '?mob(COW, zombie)', '?tamed ?baby', '?mob(cow) not ?nametagged', '?unknown', 'not ?unknown', '?', '?mob', 'noise ?all trailing']
entities = [('cow', False, False, 'NULL', False, False), ('cow', True, True, 'Friendly!', True, True), ('zombie', False, False, 'NULL', False, False)]
cases = [(rule, entity) for rule in rules for entity in entities]
(generated / 'cases.tsv').write_text('\n'.join('\t'.join([rule, *[str(x).lower() if isinstance(x, bool) else x for x in entity]]) for rule, entity in cases), encoding='utf-8')
files = [str(p) for p in generated.rglob('*.java')]
files += [str(p) for p in (source / 'de/clickism/clickmobs/predicate').glob('*.java')]
subprocess.run(['javac', '-d', str(generated / 'classes'), *files], check=True)
expected = subprocess.run(['java', '-cp', str(generated / 'classes'), 'Oracle', str(generated / 'cases.tsv')], check=True, capture_output=True, text=True).stdout.splitlines()
assert len(expected) == len(cases)

def quote(s):
    return json.dumps(s, ensure_ascii=False).replace('{', r'\{').replace('}', r'\}')

program = [*[line for line in (root.parent / 'src/main/predicate/rules.calx').read_text(encoding='utf-8').splitlines() if not line.startswith('module ')], '@test', 'fn compare() {']
for (rule, entity), answer in zip(cases, expected):
    kind, baby, tame, name, silent, leash = entity
    fields = [f'Age:{-1 if baby else 0}', f'Silent:{int(silent)}b']
    if tame: fields.append('Owner:[I;1,2,3,4]')
    if name != 'NULL': fields.append('CustomName:' + json.dumps(name))
    if leash: fields.append('leash:{X:0,Y:0,Z:0}')
    snbt = '{' + ','.join(fields) + '}'
    program.append('    {')
    program.append(f'        let tag = match parse_snbt({quote(snbt)}) {{ ok(t) => t, err(_) => panic("fixture") }}')
    program.append(f'        assert(line_matches({quote(rule)}, {quote(kind)}, tag) == {answer})')
    program.append('    }')
program += [f'    println("{len(cases)} Java/Calx predicate comparisons passed")', '}']
output = root / 'generated/differential_generated.calx'
output.write_text('\n'.join(program), encoding='utf-8')
subprocess.run(['calx', 'test', str(output)], check=True)
