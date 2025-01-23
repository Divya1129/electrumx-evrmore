from typing import Union
from evrmore.wallet import P2PKHEvrmoreAddress, CEvrmoreAddress, CEvrmoreSecret, P2SHEvrmoreAddress
from electrumx.server.utils.transaction import AssetTransaction, TransactionFailure, TxUtils
from evrmore.core.script import CScript, OP_DUP, OP_HASH160, OP_EQUALVERIFY, OP_CHECKSIG, SignatureHash, SIGHASH_ALL, OP_EVR_ASSET, OP_DROP, OP_RETURN, SIGHASH_ANYONECANPAY
from evrmore.core import b2x, lx, COutPoint, CMutableTxOut, CMutableTxIn, CMutableTransaction, Hash160

class WalletBase():
    def __init__(self):
        self.balance = 0

class Wallet(WalletBase):
    def __init__(self):
        super().__init__()


    def currencyTransaction(self, inputs,amount,address,changeAddress):
        ''' creates a transaction to just send evr '''
        gatheredCurrencySats=0
        txins, txinScripts = self._compileInputs(
            gatheredCurrencyUnspents=inputs)
        currencyOuts = self._compileCurrencyOutputs(amount, address)
        currencyChangeOut = self._compileCurrencyChangeOutput(
            currencySats=amount,
            gatheredCurrencySats=gatheredCurrencySats,
            inputCount=len(txins),
            outputCount=2,
            scriptPubKey=changeAddress)
        txouts=currencyOuts + [
                x for x in [currencyChangeOut]
                if x is not None]
        # tx = self._createTransaction(
        #     txins=txins,
        #     txinScripts=txinScripts,
        #     txouts=currencyOuts + [
        #         x for x in [currencyChangeOut]
        #         if x is not None])
        # return self.broadcast(self._txToHex(tx))
        tx = CMutableTransaction(txins, txouts)

        return tx
    

    def _compileInputs(
        self,
        gatheredCurrencyUnspents: list = None,
        gatheredSatoriUnspents: list = None,
    ) -> tuple[list, list]:
        # currency vins
        txins = []
        txinScripts = []
        for utxo in (gatheredCurrencyUnspents or []):
            txin = CMutableTxIn(COutPoint(lx(
                utxo.get('tx_hash')),
                utxo.get('tx_pos')))
            if 'scriptPubKey' in utxo:
                txinScriptPubKey = CScript(
                    bytes.fromhex(utxo.get('scriptPubKey')))
            else:
                txinScriptPubKey = CScript([
                    OP_DUP,
                    OP_HASH160,
                    Hash160(utxo.get('h160')),
                    OP_EQUALVERIFY,
                    OP_CHECKSIG])
            txins.append(txin)
            txinScripts.append(txinScriptPubKey)
        # satori vins
        for utxo in (gatheredSatoriUnspents or []):
            txin = CMutableTxIn(COutPoint(lx(
                utxo.get('tx_hash')),
                utxo.get('tx_pos')))
            if 'scriptPubKey' in utxo:
                txinScriptPubKey = CScript(
                    bytes.fromhex(utxo.get('scriptPubKey')))
            else:
                txinScriptPubKey = CScript([
                    OP_DUP,
                    OP_HASH160,
                    Hash160(utxo.get('h160')), 
                    OP_EQUALVERIFY,
                    OP_CHECKSIG,
                    OP_EVR_ASSET,
                    bytes.fromhex(
                        AssetTransaction.satoriHex(utxo.get('asset')) + 
                        TxUtils.padHexStringTo8Bytes(
                            TxUtils.intToLittleEndianHex(int(utxo.get('value'))))),
                    OP_DROP])
            txins.append(txin)
            txinScripts.append(txinScriptPubKey)
        return txins, txinScripts

              
    def _compileCurrencyOutputs(self, currencySats: int, address: str) -> list[CMutableTxOut]:
        return [CMutableTxOut(
            currencySats,
            CEvrmoreAddress(address).to_scriptPubKey()
        )]

    def _compileCurrencyChangeOutput(
        self,
        currencySats: int = 0,
        gatheredCurrencySats: int = 0,
        inputCount: int = 0,
        outputCount: int = 0,
        scriptPubKey: CScript = None,
        returnSats: bool = False,
    ) -> Union[CMutableTxOut, None, tuple[CMutableTxOut, int]]:
        currencyChange = gatheredCurrencySats - currencySats - TxUtils.estimatedFee(
            inputCount=inputCount,
            outputCount=outputCount)
        if currencyChange > 0:
            txout = CMutableTxOut(
                currencyChange,
                scriptPubKey or self._addressObj.to_scriptPubKey())
            # use *CEvrmoreAddress(self.address).to_scriptPubKey()? # supports P2SH automatically
            if returnSats:
                return txout, currencyChange
            return txout
        if currencyChange < 0:
            # go back and get more?
            raise TransactionFailure('tx: not enough currency to send')
        return None




