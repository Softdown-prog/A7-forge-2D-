/** Financial projections and loan commands share one live campaign getter. */
import type {GameState} from "../../sim/types.js";
import {createStationLedgerPort} from "../stationLedgerPort.js";
import {createMonthlyFinancePort} from "../monthlyFinancePort.js";
import {createFinancialBalancePort} from "../financialBalancePort.js";
import {createFinancialAdminOverviewPort} from "../financialAdminOverviewPort.js";
import {createBankPort} from "../bankPort.js";

/** Only composes existing ports; all accounting continues to belong to sim/. */
export function createFinanceReportsPorts(getState:()=>GameState){
 return {
  bankPort:createBankPort(getState),
  stationLedgerPort:createStationLedgerPort(getState),
  monthlyFinancePort:createMonthlyFinancePort(getState),
  financialBalancePort:createFinancialBalancePort(getState),
  financialAdminOverviewPort:createFinancialAdminOverviewPort(getState)
 };
}
