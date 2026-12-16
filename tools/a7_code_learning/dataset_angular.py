"""Synthetic Angular fixtures: standalone UI, reactivity, pipes, DI and events.

The compiler checks the real inline templates; the behavioral oracle exercises
component and provider contracts directly without starting a browser or server.
"""
import json

from ..a7_execution_environment.workspace import require
from ..a7_operator_engine.protocol import positive
from .dataset_families import Program


def _signal_counter(k):
    return (
        """import { Component, computed, signal } from '@angular/core';

@Component({
  selector: 'a7-stock-counter',
  standalone: true,
  template: '<button type="button" (click)="restock()">{{ total() }}</button>',
})
export class StockCounter {
  readonly boxes = signal(1);
  readonly total = computed(() => this.boxes() * @K@);
  restock(): void { this.boxes.update(count => count + 1); }
}
""",
        ("count + 1", "count + 2"),
        f"""const counterFixture = new StockCounter();
if (counterFixture.total() !== {k}) throw new Error('A7_ORACLE_MISMATCH');
counterFixture.restock();
counterFixture.restock();
if (counterFixture.total() !== {3 * k}) throw new Error('A7_ORACLE_MISMATCH');""",
    )


def _pipe_format(k):
    return (
        """import { Pipe, PipeTransform } from '@angular/core';

@Pipe({ name: 'parcelNotice', standalone: true })
export class ParcelNoticePipe implements PipeTransform {
  transform(weight: number, unit = 'kg'): string {
    const rounded = Math.ceil(weight);
    const label = rounded >= @K@ ? 'bulk' : 'standard';
    return [label, rounded, unit].join(' ');
  }
}
""",
        ("rounded >= @K@", "rounded > @K@"),
        f"""const noticeFixture = new ParcelNoticePipe();
if (noticeFixture.transform({k - 0.25}) !== 'bulk {k} kg' ||
    noticeFixture.transform({k - 1}, 'lb') !== 'standard {k - 1} lb') {{
  throw new Error('A7_ORACLE_MISMATCH');
}}""",
    )


def _injection_token(k):
    return (
        """import { InjectionToken, Injector, StaticProvider } from '@angular/core';

const HOURLY_PRICE = new InjectionToken<number>('A7_HOURLY_PRICE');
const BOOKING_TOTAL = new InjectionToken<(hours: number) => number>('A7_BOOKING_TOTAL');
const rateTable: StaticProvider[] = [
  { provide: HOURLY_PRICE, useValue: @K@ },
  {
    provide: BOOKING_TOTAL,
    deps: [HOURLY_PRICE],
    useFactory: (price: number) => (hours: number) => price * Math.max(1, hours),
  },
];

export function bookingPrice(hours: number): number {
  return Injector.create({ providers: rateTable }).get(BOOKING_TOTAL)(hours);
}
""",
        ("Math.max(1, hours)", "Math.max(2, hours)"),
        f"""for (const [hours, expected] of [[0, {k}], [1, {k}], [3, {3 * k}]]) {{
  if (bookingPrice(hours) !== expected) throw new Error('A7_ORACLE_MISMATCH');
}}""",
    )


def _input_lifecycle(k):
    return (
        """import { Directive, Input, OnChanges, SimpleChange, SimpleChanges } from '@angular/core';

@Directive({ selector: '[a7PageSize]', standalone: true })
export class PageSizeDirective implements OnChanges {
  @Input() a7PageSize = @K@;
  current = 1;
  ngOnChanges(changes: SimpleChanges): void {
    const change = changes['a7PageSize'];
    if (!change || typeof change.currentValue !== 'number') return;
    this.current = Math.min(@K@, Math.max(1, change.currentValue));
  }
}
""",
        ("Math.min(@K@,", "Math.min(@K@ + 1,"),
        f"""const pageFixture = new PageSizeDirective();
pageFixture.ngOnChanges({{ a7PageSize: new SimpleChange(1, {k + 8}, false) }});
pageFixture.ngOnChanges({{}});
if (pageFixture.current !== {k}) throw new Error('A7_ORACLE_MISMATCH');""",
    )


def _tracked_list(k):
    return (
        """import { Component, computed, signal } from '@angular/core';

interface Crate { readonly key: number; readonly mass: number; }

@Component({
  selector: 'a7-crate-list',
  standalone: true,
  template: '<ol>@for (crate of visible(); track crate.key) { <li>{{ crate.key }}</li> } @empty { <li>No cargo</li> }</ol>',
})
export class CrateList {
  readonly inventory = signal<readonly Crate[]>([]);
  readonly visible = computed(() =>
    this.inventory().filter(crate => crate.mass >= @K@).sort((left, right) => left.mass - right.mass)
  );
}
""",
        ("left.mass - right.mass", "right.mass - left.mass"),
        f"""const listFixture = new CrateList();
listFixture.inventory.set([
  {{ key: 7, mass: {k + 2} }}, {{ key: 8, mass: {k - 1} }}, {{ key: 9, mass: {k} }},
]);
if (JSON.stringify(listFixture.visible().map(item => item.key)) !== '[9,7]') {{
  throw new Error('A7_ORACLE_MISMATCH');
}}""",
    )


def _typed_event(k):
    return (
        """import { Component, EventEmitter, Output, signal } from '@angular/core';

@Component({
  selector: 'a7-confirm-pickup',
  standalone: true,
  template: '<button type="button" [disabled]="locked()" (click)="confirm()">Pick up</button>',
})
export class ConfirmPickup {
  readonly locked = signal(false);
  @Output() readonly pickup = new EventEmitter<number>();
  confirm(): void {
    if (this.locked()) return;
    this.locked.set(true);
    this.pickup.emit(@K@);
  }
}
""",
        ("this.locked.set(true)", "this.locked.set(false)"),
        f"""const buttonFixture = new ConfirmPickup();
const seenPickup: number[] = [];
const pickupWatch = buttonFixture.pickup.subscribe(value => seenPickup.push(value));
buttonFixture.confirm();
buttonFixture.confirm();
pickupWatch.unsubscribe();
if (seenPickup.length !== 1 || seenPickup[0] !== {k} || !buttonFixture.locked()) {{
  throw new Error('A7_ORACLE_MISMATCH');
}}""",
    )


TEMPLATES = {
    "angular": (
        ("train", "signal-counter", _signal_counter),
        ("train", "pure-pipe", _pipe_format),
        ("validation", "provider-token", _injection_token),
        ("validation", "input-lifecycle", _input_lifecycle),
        ("test", "tracked-list", _tracked_list),
        ("test", "typed-event", _typed_event),
    ),
}


def programs(variants, profile="angular"):
    require(profile in TEMPLATES, "unknown Angular profile")
    positive(variants)
    for split, family, make in TEMPLATES[profile]:
        for index in range(variants):
            k = index + 3
            source, (old, new), test = make(k)
            clean, old, new = (text.replace("@K@", str(k)) for text in (source, old, new))
            require(clean.count(old) == 1 and old != new, "ambiguous Angular mutation")
            # The tracked-list case breaks the Angular template grammar (NG5002);
            # other families retain a TypeScript parser fault (TS1005).
            if family == "tracked-list":
                syntax = clean.replace("@for (crate of visible()", "@for (crate visible()", 1)
                require(syntax != clean, "missing Angular template mutation")
            else:
                syntax = clean + "const a7IncompleteExpression = (1;\n"
            yield Program("typescript", split, f"angular-{family}", index, clean,
                          syntax, clean.replace(old, new, 1), test + "\n")
