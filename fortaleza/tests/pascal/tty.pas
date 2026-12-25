unit TTY;
interface
uses Objects, HistTTY;
function GetTTY(R: TRect): PHistTTY;
implementation
function GetTTY(R: TRect): PHistTTY;
begin
  GetTTY := new(PHistTTY, Init);
end;
end.
