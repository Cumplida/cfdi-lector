# Seguridad

## Alcance

Esta biblioteca no hace llamadas de red, no guarda datos, no tiene dependencias de ejecución y no expande entidades ni declaraciones DOCTYPE. La página de demostración (`docs/`) corre por completo en el navegador: el XML que se abre no sale de la computadora. Son vulnerabilidades, por ejemplo, un XML que haga que la biblioteca se cuelgue, lance una excepción o consuma memoria sin límite, o un problema en la página de demostración.

## Cómo reportar una vulnerabilidad

Escriba a **soporte@cumplida.com** con el asunto «Seguridad: cfdi-lector» e incluya:

- la entrada o la petición exacta que reproduce el problema;
- lo que esperaba y lo que obtuvo;
- la fecha y la hora, con zona horaria, en que lo observó.

No abra un *issue* público para una vulnerabilidad y no incluya datos personales ni de terceros. Cumplida acusa recibo
en un plazo de cinco días hábiles y da seguimiento por el mismo correo. La política general de seguridad de Cumplida
está en [cumplida.com/security](https://cumplida.com/security).

## Versiones con soporte

La más reciente publicada en este repositorio.

## Fuera de alcance

Que un CFDI con el sello alterado o cancelado ante el SAT se lea sin aviso no es una vulnerabilidad: la biblioteca no valida sellos ni consulta al SAT, y lo dice. Un campo que se lee distinto del Anexo 20 se reporta con la plantilla «Error en un texto legal o en un dato».
